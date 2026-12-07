// Cut a rectangle out of a screen recording and write it as a small H.264 MP4 proxy, then decode every frame back and
// build a contact sheet, with macOS AVFoundation and CoreImage only (no downloads; S17 step 6, the walkthrough
// capture: the recording shows the whole screen, the proxy keeps only the game view).
//
// usage: swift scripts/crop_clip.swift --in <recording.mov> --out <proxy.mp4> --crop <X>,<Y>,<W>x<H> --size <W>x<H>
//          --bitrate <bits/s> --sheet <sheet.jpg> --sheet-seconds <s> [--sheet-columns <n>] [--report <file.json>]
//
// --crop is in source pixels from the top-left corner. --size is the proxy's size (even numbers, the crop's aspect
// within 2%); the crop is scaled with a Lanczos filter. Each frame keeps its source time: a screen recording's frame
// rate varies. The source must be one upright video track tagged BT.709 (as macOS screen recordings are); the proxy is
// tagged the same and the pixels are copied without colour conversion.
// The check after writing reads the file back with AVAssetReader, decoding every frame; it passes only when every
// frame's time matches the source's (to the millisecond, counted from the first frame), the size and duration match,
// and the mean colour of every 100th frame matches what was written (within 8 of 255 per channel). The report is JSON
// on standard output (and in --report). Exit status 0 only when everything passed; on any failure the new MP4 is
// removed and no sheet or report is written. An existing --out, --sheet or --report is never replaced.
import AVFoundation
import CoreGraphics
import CoreImage
import CoreText
import Foundation
import ImageIO
import UniformTypeIdentifiers

let colourEvery = 100          // frames between colour samples
let colourTolerance = 8        // of 255, per channel, on a frame's mean colour
let timeTolerance = 0.001      // seconds, per frame
let aspectTolerance = 0.02     // crop against --size

struct Options {
    var input = ""
    var out = ""
    var crop = CGRect.zero
    var size = (0, 0)
    var bitrate = 0
    var sheet = ""
    var sheetSeconds = 0.0
    var sheetColumns = 4
    var report: String? = nil
}

/// The MP4 being written, removed again on any failure so a rerun is not blocked by a half-written file.
nonisolated(unsafe) var partialOutput: URL? = nil

func fail(_ message: String, status: Int32 = 1) -> Never {
    if let url = partialOutput { try? FileManager.default.removeItem(at: url) }
    FileHandle.standardError.write("crop_clip: \(message)\n".data(using: .utf8)!)
    exit(status)
}

/// "640x318" to (640, 318); nil unless exactly two whole numbers.
func pair(_ text: Substring) -> (Int, Int)? {
    let parts = text.split(separator: "x", omittingEmptySubsequences: false)
    guard parts.count == 2, let w = Int(parts[0]), let h = Int(parts[1]) else { return nil }
    return (w, h)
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
        case "--in": options.input = value()
        case "--out": options.out = value()
        case "--bitrate": options.bitrate = Int(value()) ?? 0
        case "--sheet": options.sheet = value()
        case "--sheet-seconds": options.sheetSeconds = Double(value()) ?? 0
        case "--sheet-columns": options.sheetColumns = Int(value()) ?? 0
        case "--report": options.report = value()
        case "--size":
            guard let size = pair(Substring(value())) else { fail("--size takes WIDTHxHEIGHT, for example 640x318") }
            options.size = size
        case "--crop":
            let parts = value().split(separator: ",", omittingEmptySubsequences: false)
            guard parts.count == 3, let x = Int(parts[0]), let y = Int(parts[1]), let (w, h) = pair(parts[2]) else {
                fail("--crop takes X,Y,WIDTHxHEIGHT in source pixels from the top-left, for example 8,62,1896x940")
            }
            options.crop = CGRect(x: x, y: y, width: w, height: h)
        default: fail("unknown option \(args[index])")
        }
        index += 1
    }
    guard !options.input.isEmpty, !options.out.isEmpty, !options.sheet.isEmpty else { fail("--in, --out and --sheet are required") }
    guard options.crop.width >= 16, options.crop.height >= 16, options.crop.minX >= 0, options.crop.minY >= 0 else {
        fail("--crop must be inside the picture and at least 16 pixels each way")
    }
    let (w, h) = options.size
    guard (16...7680).contains(w), (16...7680).contains(h), w % 2 == 0, h % 2 == 0 else { fail("--size must be even numbers 16-7680") }
    let aspects = (Double(w) / Double(h)) / Double(options.crop.width / options.crop.height)
    guard abs(aspects - 1) <= aspectTolerance else {
        fail("--size \(w)x\(h) would stretch the \(Int(options.crop.width))x\(Int(options.crop.height)) crop by \(Int((abs(aspects - 1) * 100).rounded()))%")
    }
    guard options.bitrate >= 100_000 else { fail("--bitrate must be at least 100000 bits per second") }
    guard options.sheetSeconds > 0, (1...12).contains(options.sheetColumns) else {
        fail("--sheet-seconds must be above 0 and --sheet-columns 1-12")
    }
    return options
}

func videoTrack(_ asset: AVURLAsset) async throws -> AVAssetTrack {
    let tracks = try await asset.loadTracks(withMediaType: .video)
    guard tracks.count == 1 else { fail("\(asset.url.lastPathComponent) has \(tracks.count) video tracks, not 1") }
    return tracks[0]
}

/// The track's colour tags (primaries, transfer, matrix); fails unless all are BT.709.
func requireBT709(_ track: AVAssetTrack) async throws -> [String] {
    let descriptions = try await track.load(.formatDescriptions)
    guard let description = descriptions.first else { fail("the recording has no format description") }
    let keys = [kCVImageBufferColorPrimariesKey, kCVImageBufferTransferFunctionKey, kCVImageBufferYCbCrMatrixKey]
    let tags = keys.map { (CMFormatDescriptionGetExtension(description, extensionKey: $0) as? String) ?? "untagged" }
    let wanted = [kCVImageBufferColorPrimaries_ITU_R_709_2, kCVImageBufferTransferFunction_ITU_R_709_2,
                  kCVImageBufferYCbCrMatrix_ITU_R_709_2].map { $0 as String }
    guard tags == wanted else { fail("the recording is tagged \(tags.joined(separator: ", ")), not BT.709; the proxy would be mislabelled") }
    return tags
}

func bgraReader(_ asset: AVURLAsset, track: AVAssetTrack) throws -> (AVAssetReader, AVAssetReaderTrackOutput) {
    let reader = try AVAssetReader(asset: asset)
    let output = AVAssetReaderTrackOutput(track: track, outputSettings: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
    output.alwaysCopiesSampleData = false
    reader.add(output)
    guard reader.startReading() else { fail("cannot read \(asset.url.lastPathComponent): \(reader.error?.localizedDescription ?? "unknown")") }
    return (reader, output)
}

/// A picture's mean colour as 0-255 red, green, blue, with no colour conversion.
func meanColour(_ picture: CIImage, context: CIContext) -> [Int] {
    let average = picture.applyingFilter("CIAreaAverage", parameters: [kCIInputExtentKey: CIVector(cgRect: picture.extent)])
    var pixel = [UInt8](repeating: 0, count: 4)
    context.render(average, toBitmap: &pixel, rowBytes: 4, bounds: CGRect(x: 0, y: 0, width: 1, height: 1), format: .RGBA8, colorSpace: nil)
    return [Int(pixel[0]), Int(pixel[1]), Int(pixel[2])]
}

/// What was written: each frame's time from the first, and the mean colour of every colourEvery-th frame.
struct Written { let times: [Double]; let colours: [Int: [Int]]; let source: (Int, Int); let duration: Double; let tags: [String] }

/// Crop, scale and write every source frame at its own time.
func encode(_ options: Options, input: URL, output: URL) async throws -> Written {
    let asset = AVURLAsset(url: input)
    let track = try await videoTrack(asset)
    let natural = try await track.load(.naturalSize)
    let transform = try await track.load(.preferredTransform)
    let range = try await track.load(.timeRange)
    guard transform.isIdentity else { fail("the recording is rotated or flipped; this script handles upright recordings only") }
    let tags = try await requireBT709(track)
    let source = (Int(natural.width), Int(natural.height))
    guard options.crop.maxX <= natural.width, options.crop.maxY <= natural.height else {
        fail("--crop goes outside the \(source.0)x\(source.1) picture")
    }
    // CoreImage counts rows from the bottom; --crop counts them from the top.
    let cut = CGRect(x: options.crop.minX, y: natural.height - options.crop.maxY, width: options.crop.width, height: options.crop.height)
    let (width, height) = options.size
    let scaleY = Double(height) / cut.height, scaleX = Double(width) / cut.width
    let bounds = CGRect(x: 0, y: 0, width: width, height: height)
    let (reader, readerOutput) = try bgraReader(asset, track: track)

    guard let writer = try? AVAssetWriter(outputURL: output, fileType: .mp4) else { fail("cannot write \(output.path)") }
    partialOutput = output
    let settings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: width, AVVideoHeightKey: height,
        AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
                                    AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2,
                                    AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2],
        AVVideoCompressionPropertiesKey: [AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
                                          AVVideoAverageBitRateKey: options.bitrate,
                                          AVVideoMaxKeyFrameIntervalDurationKey: 1.0]]
    let input = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
    input.expectsMediaDataInRealTime = false
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
        kCVPixelBufferWidthKey as String: width, kCVPixelBufferHeightKey as String: height])
    guard writer.canAdd(input) else { fail("the writer refused the video settings") }
    writer.add(input)
    guard writer.startWriting() else { fail("cannot start writing: \(writer.error?.localizedDescription ?? "unknown")") }

    let context = CIContext(options: [.workingColorSpace: NSNull()])  // copy the pixels, no colour conversion
    var first = CMTime.invalid, last = CMTime.invalid
    var times: [Double] = [], colours: [Int: [Int]] = [:]
    while let sample = readerOutput.copyNextSampleBuffer() {
        autoreleasepool {  // release each frame's Core Image work before the next
            guard let buffer = CMSampleBufferGetImageBuffer(sample) else { fail("frame \(times.count) of the recording has no picture") }
            if times.isEmpty, (CVPixelBufferGetWidth(buffer), CVPixelBufferGetHeight(buffer)) != source {
                fail("the recording's frames are \(CVPixelBufferGetWidth(buffer))x\(CVPixelBufferGetHeight(buffer)), not \(source.0)x\(source.1)")
            }
            let time = CMSampleBufferGetPresentationTimeStamp(sample)
            if !first.isValid { first = time; writer.startSession(atSourceTime: time) }
            while !input.isReadyForMoreMediaData {
                if writer.status != .writing { fail("writing stopped: \(writer.error?.localizedDescription ?? "unknown")") }
                Thread.sleep(forTimeInterval: 0.005)
            }
            guard let pool = adaptor.pixelBufferPool else { fail("the writer has no pixel buffer pool: \(writer.error?.localizedDescription ?? "unknown")") }
            var made: CVPixelBuffer?
            guard CVPixelBufferPoolCreatePixelBuffer(nil, pool, &made) == kCVReturnSuccess, let target = made else {
                fail("cannot make a pixel buffer")
            }
            let picture = CIImage(cvPixelBuffer: buffer).cropped(to: cut).clampedToExtent()
                .transformed(by: CGAffineTransform(translationX: -cut.minX, y: -cut.minY))
                .applyingFilter("CILanczosScaleTransform", parameters: [kCIInputScaleKey: scaleY, kCIInputAspectRatioKey: scaleX / scaleY])
                .cropped(to: bounds)
            context.render(picture, to: target, bounds: bounds, colorSpace: nil)
            if times.count % colourEvery == 0 { colours[times.count] = meanColour(CIImage(cvPixelBuffer: target), context: context) }
            guard adaptor.append(target, withPresentationTime: time) else {
                fail("frame \(times.count) was not written: \(writer.error?.localizedDescription ?? "unknown")")
            }
            times.append((time - first).seconds)
            last = time
        }
    }
    guard reader.status == .completed else { fail("reading the recording stopped: \(reader.error?.localizedDescription ?? "unknown")") }
    guard times.count >= 2 else { fail("the recording has \(times.count) frames") }
    input.markAsFinished()
    // The last frame lasts to the end of the recording's video track; if the track ends at its last frame, so does the
    // proxy.
    let end = range.end
    if CMTimeCompare(end, last) > 0 { writer.endSession(atSourceTime: end) }
    await writer.finishWriting()
    guard writer.status == .completed else { fail("writing failed: \(writer.error?.localizedDescription ?? "unknown")") }
    return Written(times: times, colours: colours, source: source, duration: (CMTimeMaximum(end, last) - first).seconds, tags: tags)
}

func drawSheet(_ images: [(Double, CGImage)], columns wanted: Int, to url: URL) {
    let columns = min(wanted, images.count)
    let rows = (images.count + columns - 1) / columns
    let cellWidth = 480, cellHeight = 480 * images[0].1.height / images[0].1.width, gap = 6
    let width = columns * cellWidth + (columns + 1) * gap, height = rows * cellHeight + (rows + 1) * gap
    guard let context = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                                  space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                  bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { fail("cannot draw the sheet") }
    context.setFillColor(gray: 0.12, alpha: 1)
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    let font = CTFontCreateWithName("Helvetica-Bold" as CFString, 18, nil)
    for (position, (seconds, image)) in images.enumerated() {
        let x = gap + (position % columns) * (cellWidth + gap)
        let y = height - (position / columns + 1) * (cellHeight + gap)
        context.draw(image, in: CGRect(x: x, y: y, width: cellWidth, height: cellHeight))
        let text = NSAttributedString(string: String(format: "%.1f s", seconds), attributes: [
            NSAttributedString.Key(kCTFontAttributeName as String): font,
            NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(gray: 1, alpha: 1)])
        context.setFillColor(gray: 0, alpha: 0.55)
        context.fill(CGRect(x: x, y: y, width: 90, height: 28))
        context.textPosition = CGPoint(x: x + 8, y: y + 8)
        CTLineDraw(CTLineCreateWithAttributedString(text), context)
    }
    guard let sheet = context.makeImage(),
          let destination = CGImageDestinationCreateWithURL(url as CFURL, UTType.jpeg.identifier as CFString, 1, nil)
    else { fail("cannot write \(url.path)") }
    CGImageDestinationAddImage(destination, sheet, [kCGImageDestinationLossyCompressionQuality: 0.85] as CFDictionary)
    guard CGImageDestinationFinalize(destination) else {
        try? FileManager.default.removeItem(at: url)
        fail("cannot write \(url.path)")
    }
}

/// What the written file decodes to: each frame's time from the first, the sampled mean colours, the sheet's frames.
struct Decoded { let times: [Double]; let colours: [Int: [Int]]; let size: (Int, Int); let duration: Double; let sheet: [(Double, CGImage)] }

func decode(_ options: Options, url: URL) async throws -> Decoded {
    let asset = AVURLAsset(url: url)
    let track = try await videoTrack(asset)
    let size = try await track.load(.naturalSize)
    let duration = try await asset.load(.duration)
    let (reader, output) = try bgraReader(asset, track: track)
    let context = CIContext(options: [.workingColorSpace: NSNull()])
    var first = CMTime.invalid, nextSheet = 0.0
    var times: [Double] = [], colours: [Int: [Int]] = [:], sheet: [(Double, CGImage)] = []
    while let sample = output.copyNextSampleBuffer() {
        autoreleasepool {
            guard let buffer = CMSampleBufferGetImageBuffer(sample) else { fail("decoded frame \(times.count) has no picture") }
            let time = CMSampleBufferGetPresentationTimeStamp(sample)
            if !first.isValid { first = time }
            let seconds = (time - first).seconds
            let picture = CIImage(cvPixelBuffer: buffer)
            if times.count % colourEvery == 0 { colours[times.count] = meanColour(picture, context: context) }
            if seconds >= nextSheet {
                if let image = context.createCGImage(picture, from: picture.extent) { sheet.append((seconds, image)) }
                nextSheet += options.sheetSeconds
            }
            times.append(seconds)
        }
    }
    guard reader.status == .completed else { fail("decoding stopped: \(reader.error?.localizedDescription ?? "unknown")") }
    return Decoded(times: times, colours: colours, size: (Int(size.width), Int(size.height)), duration: duration.seconds, sheet: sheet)
}

/// The checks, each with its result, and whether all passed.
func compare(_ written: Written, _ decoded: Decoded, size: (Int, Int)) -> ([String: Any], Bool) {
    let sameCount = written.times.count == decoded.times.count
    let worstTime = sameCount ? zip(written.times, decoded.times).map { abs($0 - $1) }.max() ?? 0 : .infinity
    let increasing = zip(decoded.times, decoded.times.dropFirst()).allSatisfy { $0 < $1 }
    let worstColour = written.colours.map { frame, colour in
        guard let back = decoded.colours[frame] else { return Int.max }
        return zip(colour, back).map { abs($0 - $1) }.max() ?? 0
    }.max() ?? Int.max
    let checks: [String: Any] = [
        "frames": ["written": written.times.count, "decoded": decoded.times.count, "passed": sameCount],
        "frame_times": ["worst_difference_s": sameCount ? (worstTime * 1_000_000).rounded() / 1_000_000 : -1,
                        "increasing": increasing, "passed": sameCount && increasing && worstTime <= timeTolerance],
        "size_px": ["wanted": [size.0, size.1], "decoded": [decoded.size.0, decoded.size.1], "passed": decoded.size == size],
        "duration_s": ["wanted": (written.duration * 1000).rounded() / 1000, "decoded": (decoded.duration * 1000).rounded() / 1000,
                       "passed": abs(decoded.duration - written.duration) <= timeTolerance * 2],
        "mean_colour": ["frames_sampled": written.colours.count, "worst_difference_of_255": worstColour,
                        "passed": worstColour <= colourTolerance],
        "sheet": ["frames": decoded.sheet.count, "passed": !decoded.sheet.isEmpty]]
    let ok = checks.values.allSatisfy { ($0 as? [String: Any])?["passed"] as? Bool == true }
    return (checks, ok)
}

let options = parse(CommandLine.arguments)
let input = URL(fileURLWithPath: options.input)
let output = URL(fileURLWithPath: options.out)
for path in ([output.path, options.sheet] as [String?] + [options.report]).compactMap({ $0 }) where FileManager.default.fileExists(atPath: path) {
    fail("\(path) exists; choose another name")
}
let started = Date()
let written: Written
do {
    written = try await encode(options, input: input, output: output)
} catch {
    fail("cannot read \(input.lastPathComponent): \(error.localizedDescription)")
}
let decoded: Decoded
do {
    decoded = try await decode(options, url: output)
} catch {
    fail("cannot read the file back: \(error.localizedDescription)")
}
let (checks, ok) = compare(written, decoded, size: options.size)
let bytes = (try? FileManager.default.attributesOfItem(atPath: output.path)[.size] as? Int) ?? 0
var report: [String: Any] = [
    "source": input.lastPathComponent, "source_px": [written.source.0, written.source.1], "source_colour_tags": written.tags,
    "crop_px_from_top_left": [Int(options.crop.minX), Int(options.crop.minY), Int(options.crop.width), Int(options.crop.height)],
    "file": output.lastPathComponent, "size_px": [options.size.0, options.size.1], "bytes": bytes,
    "codec": "H.264 High, BT.709, Lanczos scaling", "bitrate_bps": options.bitrate,
    "encode_seconds": Int(Date().timeIntervalSince(started)), "checks": checks, "status": ok ? "passed" : "failed"]
if ok {
    drawSheet(decoded.sheet, columns: options.sheetColumns, to: URL(fileURLWithPath: options.sheet))
    report["sheet"] = URL(fileURLWithPath: options.sheet).lastPathComponent
    report["sheet_seconds"] = decoded.sheet.map { ($0.0 * 10).rounded() / 10 }
}
let json = try! JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys])
FileHandle.standardOutput.write(json + "\n".data(using: .utf8)!)
guard ok else { fail("the file did not decode as expected (report above); it was removed", status: 2) }
partialOutput = nil  // the proxy passed: keep it even if the report cannot be written
if let path = options.report {
    do { try json.write(to: URL(fileURLWithPath: path), options: .withoutOverwriting) } catch {
        fail("the proxy and sheet are written, but not the report: \(error.localizedDescription)")
    }
}
exit(0)
