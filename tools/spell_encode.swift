// 사용: spell_encode <작업 폴더> <출력 폴더> <이름=프레임수> ... : 주문별 GIF와 전체 MP4를 만든다
import AVFoundation; import ImageIO; import UniformTypeIdentifiers
let a=CommandLine.arguments; let W=960,H=540,N=4; let ko=["Wand":"기본공격","Stupefy":"스투페파이","Crucio":"크루시오"]
func load(_ p:String)->CGImage{ let s=CGImageSourceCreateWithURL(URL(fileURLWithPath:p) as CFURL,nil)!; return CGImageSourceCreateImageAtIndex(s,0,nil)! }
func ctx(_ w:Int,_ h:Int,_ d:UnsafeMutableRawPointer?=nil,_ b:Int=0)->CGContext{ let c=CGContext(data:d,width:w,height:h,bitsPerComponent:8,bytesPerRow:b,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedFirst.rawValue|CGBitmapInfo.byteOrder32Little.rawValue)!; c.interpolationQuality = .high; return c }
let mp=URL(fileURLWithPath:a[2]+"/마법_전투주문_애니메이션.mp4"); try? FileManager.default.removeItem(at:mp)
let w=try! AVAssetWriter(outputURL:mp,fileType:.mp4)
let i=AVAssetWriterInput(mediaType:.video,outputSettings:[AVVideoCodecKey:AVVideoCodecType.h264,AVVideoWidthKey:W,AVVideoHeightKey:H,AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:6_000_000]])
let ad=AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:i,sourcePixelBufferAttributes:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA,kCVPixelBufferWidthKey as String:W,kCVPixelBufferHeightKey as String:H])
w.add(i); w.startWriting(); w.startSession(atSourceTime:.zero); var t=0
for arg in a[3...]{ let q=arg.split(separator:"="); let n=String(q[0]),c=Int(q[1])!; let gw=720,gh=405
  let g=CGImageDestinationCreateWithURL(URL(fileURLWithPath:a[2]+"/마법_\(ko[n]!).gif") as CFURL,UTType.gif.identifier as CFString,c/2,nil)!
  CGImageDestinationSetProperties(g,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFLoopCount:0]] as CFDictionary); var sh:CGImage!
  for f in 0..<c { autoreleasepool{ if f%N==0 { sh=load(a[1]+"/\(n)_"+String(format:"%03d",f/N)+".png") }
    let im=sh.cropping(to:CGRect(x:0,y:(f%N)*H,width:W,height:H))!; var b:CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil,ad.pixelBufferPool!,&b); CVPixelBufferLockBaseAddress(b!,[])
    ctx(W,H,CVPixelBufferGetBaseAddress(b!),CVPixelBufferGetBytesPerRow(b!)).draw(im,in:CGRect(x:0,y:0,width:W,height:H)); CVPixelBufferUnlockBaseAddress(b!,[])
    while !i.isReadyForMoreMediaData { usleep(2000) }; ad.append(b!,withPresentationTime:CMTime(value:CMTimeValue(t),timescale:30)); t+=1
    if f%2==0 && f/2<c/2 { let x=ctx(gw,gh); x.draw(im,in:CGRect(x:0,y:0,width:gw,height:gh)); CGImageDestinationAddImage(g,x.makeImage()!,[kCGImagePropertyGIFDictionary:[kCGImagePropertyGIFUnclampedDelayTime:f/2%3==2 ? 0.06:0.07]] as CFDictionary) } } }
  print(n,CGImageDestinationFinalize(g)) }
i.markAsFinished(); let s=DispatchSemaphore(value:0); w.finishWriting{ s.signal() }; s.wait(); print(w.status.rawValue,t)
