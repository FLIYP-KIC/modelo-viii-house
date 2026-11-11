// Make an H.264 MP4 from numbered PNG frames, then decode every frame back and optionally build a contact sheet,
// with macOS AVFoundation, CoreGraphics and CoreImage only (no downloads; plan S11 step 6, S19's video route on a Mac
// where Unreal's Movie Render Queue cannot write video).
//
// usage: swift scripts/encode_clip.swift --frames <dir> --name <shot> --fps <n> --out <file.mp4>
//          [--size <W>x<H>] [--bitrate <bits/s>] [--sheet <file.jpg> --sheet-every <frames> --sheet-columns <n>]
//          [--report <file.json>]
//
// Frames must be <dir>/<shot>.0000.png, <shot>.0001.png, ... with no gaps, all the same size. --size scales the video
// (aspect kept) for a small proxy. The video is tagged BT.709, the standard for HD video made from sRGB pictures.
// The check after writing reads the file back with AVAssetReader, decoding every frame (the substitute for FFmpeg's
// full decode in docs/VALIDATION.md); it fails unless the frame count, size and duration match. The report is JSON on
// standard output (and in --report). Exit status 0 only when everything passed; on any failure the new file is removed,
// so a rerun is not blocked. An existing --out is never replaced.
import AVFoundation
import CoreGraphics
import CoreImage
import CoreText
import Foundation
import ImageIO
import UniformTypeIdentifiers

struct Options {
    var frames = ""
    var name = ""
    var fps = 0
    var out = ""
    var size: (Int, Int)? = nil
    var bitrate = 0
    var sheet: String? = nil
    var sheetEvery = 0
    var sheetColumns = 4
    var report: String? = nil
}

/// The MP4 being written, removed again on any failure so a rerun is not blocked by a half-written file.
nonisolated(unsafe) var partialOutput: URL? = nil

func fail(_ message: String, status: Int32 = 1) -> Never {
    if let url = partialOutput { try? FileManager.default.removeItem(at: url) }
    FileHandle.standardError.write("encode_clip: \(message)\n".data(using: .utf8)!)
    exit(status)
}

func parse(_ args: [String]) -> Options {
    var options = Options()
    var index = 1
    func value() -> String {
        index += 1
        guard index < args.count else { fail("\(args[index - 1]) needs a value") }
        return args[index]
    }
    while index < args.count {
        switch args[index] {
        case "--frames": options.frames = value()
        case "--name": options.name = value()
        case "--fps": options.fps = Int(value()) ?? 0
        case "--out": options.out = value()
        case "--bitrate": options.bitrate = Int(value()) ?? -1
        case "--sheet": options.sheet = value()
        case "--sheet-every": options.sheetEvery = Int(value()) ?? 0
        case "--sheet-columns": options.sheetColumns = Int(value()) ?? 0
        case "--report": options.report = value()
        case "--size":
            let parts = value().split(separator: "x").compactMap { Int($0) }
            guard parts.count == 2 else { fail("--size takes WIDTHxHEIGHT, for example 640x360") }
            options.size = (parts[0], parts[1])
        default: fail("unknown option \(args[index])")
        }
        index += 1
    }
    guard !options.frames.isEmpty, !options.out.isEmpty else { fail("--frames and --out are required") }
    guard options.name.range(of: "^[a-z][a-z0-9-]*$", options: .regularExpression) != nil else {
        fail("--name must be a shot id: lower-case letters, digits and hyphens")
    }
    guard (1...120).contains(options.fps) else { fail("--fps must be 1-120") }
    guard options.bitrate >= 0 else { fail("--bitrate must be a whole number of bits per second") }
    if let (w, h) = options.size, !(16...7680).contains(w) || !(16...7680).contains(h) || w % 2 != 0 || h % 2 != 0 {
        fail("--size must be even numbers 16-7680")
    }
    if options.sheet != nil && (options.sheetEvery < 1 || !(1...12).contains(options.sheetColumns)) {
        fail("--sheet needs --sheet-every of at least 1 and --sheet-columns 1-12")
    }
    return options
}

/// The frame files in order; fails on gaps or stray numbering.
func frameFiles(_ options: Options) -> [URL] {
    let folder = URL(fileURLWithPath: options.frames, isDirectory: true)
    let pattern = "^" + NSRegularExpression.escapedPattern(for: options.name) + "\\.([0-9]{4})\\.png$"
    guard let names = try? FileManager.default.contentsOfDirectory(atPath: folder.path) else {
        fail("cannot read the folder \(folder.path)")
    }
    let regex = try! NSRegularExpression(pattern: pattern)
    var numbered: [(Int, URL)] = []
    for name in names {
        let range = NSRange(name.startIndex..., in: name)
        if let match = regex.firstMatch(in: name, range: range), let r = Range(match.range(at: 1), in: name) {
            numbered.append((Int(name[r])!, folder.appendingPathComponent(name)))
        }
    }
    numbered.sort { $0.0 < $1.0 }
    guard numbered.count >= 2 else { fail("found \(numbered.count) frames named \(options.name).NNNN.png; need 2 or more") }
    for (position, entry) in numbered.enumerated() where entry.0 != position {
        fail("frame numbers must run 0, 1, 2, ... without gaps; \(position) is missing")
    }
    return numbered.map { $0.1 }
}

func loadImage(_ url: URL) -> CGImage {
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else { fail("cannot read \(url.lastPathComponent)") }
    return image
}

func videoSettings(_ options: Options, width: Int, height: Int, source: (Int, Int)) -> [String: Any] {
    var settings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: width, AVVideoHeightKey: height,
        AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
                                    AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2,
                                    AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2]]
    var compression: [String: Any] = [AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
                                      AVVideoMaxKeyFrameIntervalKey: options.fps]
    if options.bitrate > 0 { compression[AVVideoAverageBitRateKey] = options.bitrate }
    settings[AVVideoCompressionPropertiesKey] = compression
    if (width, height) != source { settings[AVVideoScalingModeKey] = AVVideoScalingModeResizeAspect }
    return settings
}

func pixelBuffer(_ image: CGImage, pool: CVPixelBufferPool) -> CVPixelBuffer {
    var made: CVPixelBuffer?
    guard CVPixelBufferPoolCreatePixelBuffer(nil, pool, &made) == kCVReturnSuccess, let buffer = made else {
        fail("cannot make a pixel buffer")
    }
    CVPixelBufferLockBaseAddress(buffer, [])
    defer { CVPixelBufferUnlockBaseAddress(buffer, []) }
    guard let context = CGContext(data: CVPixelBufferGetBaseAddress(buffer), width: image.width, height: image.height,
                                  bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(buffer),
                                  space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                  bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)
    else { fail("cannot draw into a pixel buffer") }
    context.draw(image, in: CGRect(x: 0, y: 0, width: image.width, height: image.height))
    return buffer
}

/// Write every frame; returns the source size.
func encode(_ options: Options, files: [URL], output: URL) async -> (Int, Int) {
    let first = loadImage(files[0])
    let source = (first.width, first.height)
    let (width, height) = options.size ?? source
    guard let writer = try? AVAssetWriter(outputURL: output, fileType: .mp4) else { fail("cannot write \(output.path)") }
    partialOutput = output
    let input = AVAssetWriterInput(mediaType: .video, outputSettings: videoSettings(options, width: width, height: height, source: source))
    input.expectsMediaDataInRealTime = false
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
        kCVPixelBufferWidthKey as String: source.0, kCVPixelBufferHeightKey as String: source.1])
    guard writer.canAdd(input) else { fail("the writer refused the video settings") }
    writer.add(input)
    guard writer.startWriting() else { fail("cannot start writing: \(writer.error?.localizedDescription ?? "unknown")") }
    writer.startSession(atSourceTime: .zero)
    for (index, url) in files.enumerated() {
        autoreleasepool {  // release each decoded picture before the next (288 frames at 1080p would be about 2 GB)
            let image = index == 0 ? first : loadImage(url)
            guard (image.width, image.height) == source else {
                fail("\(url.lastPathComponent) is \(image.width)x\(image.height), not \(source.0)x\(source.1)")
            }
            while !input.isReadyForMoreMediaData {
                if writer.status != .writing { fail("writing stopped: \(writer.error?.localizedDescription ?? "unknown")") }
                Thread.sleep(forTimeInterval: 0.005)
            }
            guard let pool = adaptor.pixelBufferPool else { fail("the writer has no pixel buffer pool: \(writer.error?.localizedDescription ?? "unknown")") }
            let time = CMTime(value: CMTimeValue(index), timescale: CMTimeScale(options.fps))
            guard adaptor.append(pixelBuffer(image, pool: pool), withPresentationTime: time) else {
                fail("frame \(index) was not written: \(writer.error?.localizedDescription ?? "unknown")")
            }
        }
    }
    input.markAsFinished()
    await writer.finishWriting()
    guard writer.status == .completed else { fail("writing failed: \(writer.error?.localizedDescription ?? "unknown")") }
    return source
}

func drawSheet(_ images: [(Int, CGImage)], options: Options, to url: URL) {
    let columns = min(options.sheetColumns, images.count)
    let rows = (images.count + columns - 1) / columns
    let cellWidth = 480, cellHeight = 480 * images[0].1.height / images[0].1.width, gap = 6
    let width = columns * cellWidth + (columns + 1) * gap, height = rows * cellHeight + (rows + 1) * gap
    guard let context = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                                  space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                  bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { fail("cannot draw the sheet") }
    context.setFillColor(gray: 0.12, alpha: 1)
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    let font = CTFontCreateWithName("Helvetica-Bold" as CFString, 18, nil)
    for (position, (frame, image)) in images.enumerated() {
        let x = gap + (position % columns) * (cellWidth + gap)
        let y = height - (position / columns + 1) * (cellHeight + gap)
        context.draw(image, in: CGRect(x: x, y: y, width: cellWidth, height: cellHeight))
        let seconds = String(format: "%.1f s (frame %d)", Double(frame) / Double(options.fps), frame)
        let text = NSAttributedString(string: seconds, attributes: [
            NSAttributedString.Key(kCTFontAttributeName as String): font,
            NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(gray: 1, alpha: 1)])
        context.setFillColor(gray: 0, alpha: 0.55)
        context.fill(CGRect(x: x, y: y, width: 190, height: 28))
        context.textPosition = CGPoint(x: x + 8, y: y + 8)
        CTLineDraw(CTLineCreateWithAttributedString(text), context)
    }
    guard let sheet = context.makeImage(),
          let destination = CGImageDestinationCreateWithURL(url as CFURL, UTType.jpeg.identifier as CFString, 1, nil)
    else { fail("cannot write \(url.path)") }
    CGImageDestinationAddImage(destination, sheet, [kCGImageDestinationLossyCompressionQuality: 0.85] as CFDictionary)
    guard CGImageDestinationFinalize(destination) else { fail("cannot write \(url.path)") }
}

/// Decode every frame of the written file; collects the contact-sheet frames on the way.
func decode(_ options: Options, url: URL) async throws -> [String: Any] {
    let asset = AVURLAsset(url: url)
    let tracks = try await asset.loadTracks(withMediaType: .video)
    guard tracks.count == 1 else { fail("the file has \(tracks.count) video tracks") }
    let track = tracks[0]
    let size = try await track.load(.naturalSize)
    let duration = try await asset.load(.duration)
    let reader = try AVAssetReader(asset: asset)
    let output = AVAssetReaderTrackOutput(track: track, outputSettings: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
    reader.add(output)
    guard reader.startReading() else { fail("cannot read the file back: \(reader.error?.localizedDescription ?? "unknown")") }
    let images = CIContext()
    var frames = 0, last = CMTime.negativeInfinity, ordered = true
    var sheet: [(Int, CGImage)] = []
    while let sample = output.copyNextSampleBuffer() {
        guard let buffer = CMSampleBufferGetImageBuffer(sample) else { continue }
        let time = CMSampleBufferGetPresentationTimeStamp(sample)
        if CMTimeCompare(time, last) <= 0 { ordered = false }
        last = time
        if options.sheet != nil && frames % options.sheetEvery == 0 {
            let picture = CIImage(cvPixelBuffer: buffer)
            if let image = images.createCGImage(picture, from: picture.extent) { sheet.append((frames, image)) }
        }
        frames += 1
    }
    guard reader.status == .completed else { fail("decoding stopped: \(reader.error?.localizedDescription ?? "unknown")") }
    if let path = options.sheet, !sheet.isEmpty { drawSheet(sheet, options: options, to: URL(fileURLWithPath: path)) }
    return ["decoded_frames": frames, "timestamps_increasing": ordered, "size_px": [Int(size.width), Int(size.height)],
            "duration_s": (duration.seconds * 1000).rounded() / 1000, "sheet_frames": sheet.map { $0.0 }]
}

let options = parse(CommandLine.arguments)
let output = URL(fileURLWithPath: options.out)
if FileManager.default.fileExists(atPath: output.path) { fail("\(output.path) exists; choose another --out") }
let files = frameFiles(options)
let started = Date()
let source = await encode(options, files: files, output: output)
var report: [String: Any] = ["frames_in": files.count, "fps": options.fps, "source_px": [source.0, source.1],
                             "file": output.path, "codec": "H.264 High, BT.709", "encode_seconds": Int(Date().timeIntervalSince(started))]
do {
    report.merge(try await decode(options, url: output)) { _, new in new }
} catch {
    fail("cannot read the file back: \(error.localizedDescription)")
}
let bytes = (try? FileManager.default.attributesOfItem(atPath: output.path)[.size] as? Int) ?? 0
let want = options.size ?? source
let seconds = Double(files.count) / Double(options.fps)
let ok = report["decoded_frames"] as? Int == files.count && report["timestamps_increasing"] as? Bool == true
    && report["size_px"] as? [Int] == [want.0, want.1] && abs((report["duration_s"] as? Double ?? 0) - seconds) < 0.5 / Double(options.fps)
report["bytes"] = bytes
report["expected"] = ["frames": files.count, "size_px": [want.0, want.1], "duration_s": seconds]
report["status"] = ok ? "passed" : "failed"
if let sheet = options.sheet { report["sheet"] = sheet }
let json = try! JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys])
if let path = options.report { try! json.write(to: URL(fileURLWithPath: path)) }
FileHandle.standardOutput.write(json + "\n".data(using: .utf8)!)
if ok { partialOutput = nil } else { fail("the file did not decode as expected (report above); it was removed", status: 2) }
exit(0)
