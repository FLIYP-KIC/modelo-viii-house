// Dump the painted vector paths of one PDF page as JSON with macOS CoreGraphics (no downloads).
// usage: swift scripts/extract_pdf_vectors.swift <pdf> <page 1-based> <out.json> [x0 y0 x1 y1]
// Points are PDF points with the origin at the bottom-left of the page as displayed (rotation applied).
// The optional rectangle keeps only paths whose bounds touch it. Bezier curves are flattened to 8 steps.
import CoreGraphics
import Foundation

struct GState {
    var ctm = CGAffineTransform.identity
    var lineWidth: CGFloat = 1
    var stroke: [CGFloat] = [0]
    var fill: [CGFloat] = [0]
    var dashed = false
}

final class Walker {
    var table: CGPDFOperatorTableRef!
    var state = GState()
    var saved: [GState] = []
    var subpaths: [[CGPoint]] = []
    var closed: [Bool] = []
    var curved = false
    var current: CGPoint = .zero
    var start: CGPoint = .zero
    var reopen = false
    var paths: [[String: Any]] = []
    var clip: CGRect?

    func device(_ p: CGPoint) -> CGPoint { p.applying(state.ctm) }
    func moveTo(_ p: CGPoint) { subpaths.append([device(p)]); closed.append(false); current = p; start = p; reopen = false }
    // A segment after `h` without a new `m` starts a fresh subpath at the closed one's start.
    func continuePath() { if subpaths.isEmpty || reopen { moveTo(current) } }
    func lineTo(_ p: CGPoint) {
        continuePath()
        subpaths[subpaths.count - 1].append(device(p)); current = p
    }
    func curveTo(_ c1: CGPoint, _ c2: CGPoint, _ end: CGPoint) {
        continuePath()
        let p0 = current
        for step in 1...8 {
            let t = CGFloat(step) / 8, u = 1 - t
            let x = u * u * u * p0.x + 3 * u * u * t * c1.x + 3 * u * t * t * c2.x + t * t * t * end.x
            let y = u * u * u * p0.y + 3 * u * u * t * c1.y + 3 * u * t * t * c2.y + t * t * t * end.y
            subpaths[subpaths.count - 1].append(device(CGPoint(x: x, y: y)))
        }
        current = end; curved = true
    }
    func closePath() {
        guard !subpaths.isEmpty else { return }
        closed[closed.count - 1] = true; current = start; reopen = true
    }
    func paint(_ op: String) {
        defer { subpaths = []; closed = []; curved = false; reopen = false }
        guard op != "n", !subpaths.isEmpty else { return }
        let all = subpaths.flatMap { $0 }
        let xs = all.map { $0.x }, ys = all.map { $0.y }
        let box = CGRect(x: xs.min()!, y: ys.min()!, width: xs.max()! - xs.min()!, height: ys.max()! - ys.min()!)
        if let clip, !clip.intersects(box.insetBy(dx: -0.01, dy: -0.01)) { return }
        let scale = sqrt(abs(state.ctm.a * state.ctm.d - state.ctm.b * state.ctm.c))
        let round3 = { (v: CGFloat) in (Double(v) * 1000).rounded() / 1000 }
        paths.append([
            "op": op,
            "lw": round3(state.lineWidth * scale),
            "stroke": state.stroke.map(round3),
            "fill": state.fill.map(round3),
            "dashed": state.dashed,
            "curved": curved,
            "bbox": [round3(box.minX), round3(box.minY), round3(box.maxX), round3(box.maxY)],
            "closed": closed,
            "sub": subpaths.map { $0.map { [round3($0.x), round3($0.y)] } },
        ])
    }
}

func walker(_ info: UnsafeMutableRawPointer?) -> Walker { Unmanaged<Walker>.fromOpaque(info!).takeUnretainedValue() }

func numbers(_ scanner: CGPDFScannerRef, _ count: Int) -> [CGFloat]? {
    var values: [CGFloat] = []
    for _ in 0..<count {
        var value: CGPDFReal = 0
        guard CGPDFScannerPopNumber(scanner, &value) else { return nil }
        values.insert(value, at: 0)
    }
    return values
}

func colour(_ scanner: CGPDFScannerRef) -> [CGFloat] {
    var values: [CGFloat] = []
    var value: CGPDFReal = 0
    while values.count < 4, CGPDFScannerPopNumber(scanner, &value) { values.insert(value, at: 0) }
    return values
}

let args = CommandLine.arguments
guard args.count == 4 || args.count == 8, let doc = CGPDFDocument(URL(fileURLWithPath: args[1]) as CFURL),
      let pageNumber = Int(args[2]), let page = doc.page(at: pageNumber) else {
    FileHandle.standardError.write("usage: extract_pdf_vectors.swift <pdf> <page> <out.json> [x0 y0 x1 y1]\n".data(using: .utf8)!)
    exit(1)
}
let state = Walker()
if args.count == 8 {
    let r = args[4...7].compactMap { Double($0) }
    guard r.count == 4 else { FileHandle.standardError.write("bad rectangle\n".data(using: .utf8)!); exit(1) }
    state.clip = CGRect(x: r[0], y: r[1], width: r[2] - r[0], height: r[3] - r[1])
}
let table = CGPDFOperatorTableCreate()!
state.table = table
CGPDFOperatorTableSetCallback(table, "q") { _, info in let w = walker(info); w.saved.append(w.state) }
CGPDFOperatorTableSetCallback(table, "Q") { _, info in let w = walker(info); if let s = w.saved.popLast() { w.state = s } }
CGPDFOperatorTableSetCallback(table, "cm") { scanner, info in
    guard let m = numbers(scanner, 6) else { return }
    let w = walker(info)
    w.state.ctm = CGAffineTransform(a: m[0], b: m[1], c: m[2], d: m[3], tx: m[4], ty: m[5]).concatenating(w.state.ctm)
}
CGPDFOperatorTableSetCallback(table, "w") { scanner, info in if let v = numbers(scanner, 1) { walker(info).state.lineWidth = v[0] } }
CGPDFOperatorTableSetCallback(table, "d") { scanner, info in
    var phase: CGPDFReal = 0
    var array: CGPDFArrayRef?
    _ = CGPDFScannerPopNumber(scanner, &phase)
    guard CGPDFScannerPopArray(scanner, &array), let array else { return }
    walker(info).state.dashed = CGPDFArrayGetCount(array) > 0
}
CGPDFOperatorTableSetCallback(table, "G") { scanner, info in walker(info).state.stroke = numbers(scanner, 1) ?? [0] }
CGPDFOperatorTableSetCallback(table, "RG") { scanner, info in walker(info).state.stroke = numbers(scanner, 3) ?? [0] }
CGPDFOperatorTableSetCallback(table, "K") { scanner, info in walker(info).state.stroke = numbers(scanner, 4) ?? [0] }
CGPDFOperatorTableSetCallback(table, "g") { scanner, info in walker(info).state.fill = numbers(scanner, 1) ?? [0] }
CGPDFOperatorTableSetCallback(table, "rg") { scanner, info in walker(info).state.fill = numbers(scanner, 3) ?? [0] }
CGPDFOperatorTableSetCallback(table, "k") { scanner, info in walker(info).state.fill = numbers(scanner, 4) ?? [0] }
// SC/SCN operand counts depend on the colour space, so pop what is there (CG_PDF_VERBOSE may log an underflow).
for op in ["SC", "SCN"] {
    CGPDFOperatorTableSetCallback(table, op) { scanner, info in walker(info).state.stroke = colour(scanner) }
}
for op in ["sc", "scn"] {
    CGPDFOperatorTableSetCallback(table, op) { scanner, info in walker(info).state.fill = colour(scanner) }
}
CGPDFOperatorTableSetCallback(table, "m") { scanner, info in
    if let p = numbers(scanner, 2) { walker(info).moveTo(CGPoint(x: p[0], y: p[1])) }
}
CGPDFOperatorTableSetCallback(table, "l") { scanner, info in
    if let p = numbers(scanner, 2) { walker(info).lineTo(CGPoint(x: p[0], y: p[1])) }
}
CGPDFOperatorTableSetCallback(table, "c") { scanner, info in
    guard let p = numbers(scanner, 6) else { return }
    walker(info).curveTo(CGPoint(x: p[0], y: p[1]), CGPoint(x: p[2], y: p[3]), CGPoint(x: p[4], y: p[5]))
}
CGPDFOperatorTableSetCallback(table, "v") { scanner, info in
    guard let p = numbers(scanner, 4) else { return }
    let w = walker(info)
    w.curveTo(w.current, CGPoint(x: p[0], y: p[1]), CGPoint(x: p[2], y: p[3]))
}
CGPDFOperatorTableSetCallback(table, "y") { scanner, info in
    guard let p = numbers(scanner, 4) else { return }
    let end = CGPoint(x: p[2], y: p[3])
    walker(info).curveTo(CGPoint(x: p[0], y: p[1]), end, end)
}
CGPDFOperatorTableSetCallback(table, "h") { _, info in walker(info).closePath() }
CGPDFOperatorTableSetCallback(table, "re") { scanner, info in
    guard let r = numbers(scanner, 4) else { return }
    let w = walker(info)
    w.moveTo(CGPoint(x: r[0], y: r[1]))
    w.lineTo(CGPoint(x: r[0] + r[2], y: r[1]))
    w.lineTo(CGPoint(x: r[0] + r[2], y: r[1] + r[3]))
    w.lineTo(CGPoint(x: r[0], y: r[1] + r[3]))
    w.closePath()
}
// Callbacks are C function pointers and cannot capture the operator name, hence one per operator.
CGPDFOperatorTableSetCallback(table, "S") { _, info in walker(info).paint("S") }
CGPDFOperatorTableSetCallback(table, "s") { _, info in let w = walker(info); w.closePath(); w.paint("S") }
CGPDFOperatorTableSetCallback(table, "f") { _, info in walker(info).paint("f") }
CGPDFOperatorTableSetCallback(table, "F") { _, info in walker(info).paint("f") }
CGPDFOperatorTableSetCallback(table, "f*") { _, info in walker(info).paint("f") }
CGPDFOperatorTableSetCallback(table, "B") { _, info in walker(info).paint("B") }
CGPDFOperatorTableSetCallback(table, "B*") { _, info in walker(info).paint("B") }
CGPDFOperatorTableSetCallback(table, "b") { _, info in let w = walker(info); w.closePath(); w.paint("B") }
CGPDFOperatorTableSetCallback(table, "b*") { _, info in let w = walker(info); w.closePath(); w.paint("B") }
CGPDFOperatorTableSetCallback(table, "n") { _, info in walker(info).paint("n") }
// Form XObjects are walked recursively with their own matrix; images are ignored.
CGPDFOperatorTableSetCallback(table, "Do") { scanner, info in
    var name: UnsafePointer<CChar>?
    guard CGPDFScannerPopName(scanner, &name), let name else { return }
    let parent = CGPDFScannerGetContentStream(scanner)
    var stream: CGPDFStreamRef?
    guard let object = CGPDFContentStreamGetResource(parent, "XObject", name),
          CGPDFObjectGetValue(object, .stream, &stream), let stream, let dict = CGPDFStreamGetDictionary(stream) else { return }
    var subtype: UnsafePointer<CChar>?
    guard CGPDFDictionaryGetName(dict, "Subtype", &subtype), let subtype, String(cString: subtype) == "Form" else { return }
    let w = walker(info)
    w.saved.append(w.state)
    var matrix: CGPDFArrayRef?
    if CGPDFDictionaryGetArray(dict, "Matrix", &matrix), let matrix {
        var m = [CGFloat](repeating: 0, count: 6)
        for i in 0..<6 { var v: CGPDFReal = 0; _ = CGPDFArrayGetNumber(matrix, i, &v); m[i] = v }
        w.state.ctm = CGAffineTransform(a: m[0], b: m[1], c: m[2], d: m[3], tx: m[4], ty: m[5]).concatenating(w.state.ctm)
    }
    var resources: CGPDFDictionaryRef?
    if !CGPDFDictionaryGetDictionary(dict, "Resources", &resources) { resources = dict }
    let content = CGPDFContentStreamCreateWithStream(stream, resources!, parent)
    let inner = CGPDFScannerCreate(content, w.table, info)
    CGPDFScannerScan(inner)
    if let s = w.saved.popLast() { w.state = s }
}

// Start from the page's display transform so rotated pages (/Rotate) come out as they are viewed.
let media = page.getBoxRect(.mediaBox)
let turned = page.rotationAngle % 180 != 0
let box = CGRect(x: 0, y: 0, width: turned ? media.height : media.width, height: turned ? media.width : media.height)
state.state.ctm = page.getDrawingTransform(.mediaBox, rect: box, rotate: 0, preserveAspectRatio: true)
let info = Unmanaged.passUnretained(state).toOpaque()
let content = CGPDFContentStreamCreateWithPage(page)
let scanner = CGPDFScannerCreate(content, table, info)
guard CGPDFScannerScan(scanner) else { FileHandle.standardError.write("could not scan page\n".data(using: .utf8)!); exit(1) }
let report: [String: Any] = [
    "source": URL(fileURLWithPath: args[1]).lastPathComponent,
    "page": pageNumber,
    "rotation": page.rotationAngle,
    "media_box": [box.minX, box.minY, box.maxX, box.maxY],
    "origin": "bottom-left, PDF points",
    "paths": state.paths,
]
let data = try JSONSerialization.data(withJSONObject: report, options: [.sortedKeys])
try data.write(to: URL(fileURLWithPath: args[3]))
print("\(state.paths.count) paths written to \(args[3])")
