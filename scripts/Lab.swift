// A disposable AppKit sheet. Only button events advance the walkthrough.
import AppKit

let app = NSApplication.shared
app.setActivationPolicy(.regular)
let trace = URL(fileURLWithPath: CommandLine.arguments[1])
let fixed = CommandLine.arguments[2] == "fixed"
let title = "Skydiver Lab " + CommandLine.arguments[3]
let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 610, height: 390),
                      styleMask: [.titled, .closable], backing: .buffered, defer: false)
window.title = title
window.isReleasedWhenClosed = false

func label(_ text: String, _ x: Int, _ y: Int, _ width: Int, _ size: CGFloat,
           _ color: NSColor = .labelColor) -> NSTextField {
    let field = NSTextField(labelWithString: text)
    field.font = .systemFont(ofSize: size, weight: .semibold)
    field.textColor = color
    field.frame = NSRect(x: x, y: y, width: width, height: Int(size * 1.6))
    window.contentView!.addSubview(field)
    return field
}

final class Sheet: NSObject {
    let names = ["before", "sorted", "undone", "edited"]
    let original = [50, 120, 30]
    var amounts = [50, 120, 30]
    var total = 200
    var automatic = true
    var step = 0
    var snapshots: [String: Any] = [:]
    var buttons: [NSButton] = []
    let cells = (0..<3).map { label("", 120, 248 - 41 * $0, 200, 23) }
    let sum = label("", 382, 173, 190, 56, .systemBlue)
    let message = label("", 36, 101, 550, 16, .secondaryLabelColor)

    func start() {
        _ = label(title, 36, 321, 340, 26)
        _ = label(fixed ? "FIXED  /  DEMO" : "SEEDED BUG  /  DEMO", 388, 332, 206, 14, .secondaryLabelColor)
        _ = label("AMOUNTS", 36, 289, 180, 13, .secondaryLabelColor)
        _ = label("TOTAL", 386, 267, 174, 13, .secondaryLabelColor)
        for (i, text) in ["1. Sort", "2. Undo", "3. Edit 50 to 75"].enumerated() {
            _ = label("A\(i + 1)", 36, 252 - 41 * i, 65, 17, .secondaryLabelColor)
            let b = NSButton(title: text, target: self, action: #selector(advance(_:)))
            b.tag = i
            b.bezelStyle = .rounded
            b.controlSize = .large
            b.frame = NSRect(x: 29 + 185 * i, y: 35, width: 181, height: 44)
            window.contentView!.addSubview(b)
            buttons.append(b)
        }
        render()
    }

    @objc func advance(_ button: NSButton) {
        guard step == button.tag else { return }
        switch step {
        case 0: amounts.sort(by: >)
        case 1:
            amounts = original
            automatic = fixed // Intentional regression: Undo can freeze the displayed sum.
        case 2: amounts[0] = 75
        default: return
        }
        if automatic { total = amounts.reduce(0, +) }
        step += 1
        render()
    }

    func render() {
        for (i, b) in buttons.enumerated() {
            cells[i].stringValue = String(amounts[i])
            b.isEnabled = step == i
        }
        sum.stringValue = String(total)
        message.stringValue = ["Start by sorting the amounts.", "Sorted. Undo once.",
            "The total looks right. Try an edit.", "Done. Check whether the total updated."][step]
        snapshots[names[step]] = ["amounts": cells.map { $0.integerValue }, "total": sum.integerValue]
        do {
            try JSONSerialization.data(withJSONObject: snapshots, options: .sortedKeys)
                .write(to: trace, options: .atomic)
        } catch { app.terminate(nil) }
    }
}

let sheet = Sheet()
window.center()
window.makeKeyAndOrderFront(nil)
app.activate(ignoringOtherApps: true)
sheet.start()
let bundlePath = Bundle.main.bundlePath
let expires = Date(timeIntervalSinceNow: 140)
_ = Timer.scheduledTimer(withTimeInterval: 0.5, repeats: true) { _ in
    if !window.isVisible || !FileManager.default.fileExists(atPath: bundlePath) || Date() > expires {
        app.terminate(nil)
    }
}
app.run()
