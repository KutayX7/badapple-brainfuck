import time
import cv2
import bf

type Resolution = tuple[int, int]

#==[CONFIG]======================================================================
# WARNING: Make sure to calibrate the resolutions properly for your terminal!
reference_resolution: Resolution = (320, 240) # Resolution of the reference
size: Resolution = (200, 80) # Resolution of the brainfuck code
size2: Resolution = (50, 20) # Resolution of the output of the brainfuck code
# WARNING: `targetFPS` must be equal to the framerate of the input video!
targetFPS: float = 30.0
video_filename: str = "badapple.mp4"
sound_filename: str = "badapple.mp3" # make it empty ("") to disable sound
#==============================================================================

number_cache: dict[int, str] = {}
sizeX = size[0]
sizeY = size[1]
sizeX2 = size2[0]
sizeY2 = size2[1]
listY = [y for y in range(sizeY)]
listX = [x for x in range(sizeX)]
listY2 = [y for y in range(sizeY2)]
listX2 = [x for x in range(sizeX2)]
fps = targetFPS

def clear_screen() -> None:
    print("\033[2J\033[H")

def get_factors(num: int) -> list[int]:
    found: list[int] = []
    for i in range(num):
        if num % (i + 1) == 0:
            found.append(i + 1)
    return found

def num_to_bf(num: int) -> str:
    num = num % 256
    if num in number_cache:
        return number_cache[num]
    if num == 0:
        return ""
    if num == 1:
        return "+"
    if num == 255:
        return "-"
    num2 = 256 - num
    outputs: list[str] = []
    if num > num2:
        outputs.append("-" * num2)
    else:
        outputs.append("+" * num)
    if num > 15:
        factors = get_factors(num)
        l = len(factors)
        if l > 2:
            if l % 2 == 0:
                for i in range(int(l//2 - 1)):
                    outputs.append(">" + ("+" * factors[i + 1]) + "[<" + ("+" * factors[l - i - 2]) + ">-]<")
            else:
                for i in range(int((l+1)//2 - 1)):
                    outputs.append(">" + ("+" * factors[i + 1]) + "[<" + ("+" * factors[l - i - 2]) + ">-]<")
        else:
            outputs.append(num_to_bf(num - 1) + "+")
            outputs.append(num_to_bf(num + 1) + "-")
    if num2 > 15:
        factors = get_factors(num2)
        l = len(factors)
        if l > 2:
            if l % 2 == 0:
                for i in range(int(l//2 - 1)):
                    outputs.append(">" + ("+" * factors[i + 1]) + "[<" + ("-" * factors[l - i - 2]) + ">-]<")
            else:
                for i in range(int((l+1)//2 - 1)):
                    outputs.append(">" + ("+" * factors[i + 1]) + "[<" + ("-" * factors[l - i - 2]) + ">-]<")
        else:
            outputs.append(num_to_bf(num - 1) + "+")
            outputs.append(num_to_bf(num + 1) + "-")
    shortest = outputs[0]
    shortest_length = num + 4
    for ch in outputs:
        if len(ch) < shortest_length:
            shortest = ch
            shortest_length = len(ch)
    number_cache[num] = shortest
    return shortest

for z in range(256):
    print("\033[2J\033[H" + num_to_bf(z))

cap = cv2.VideoCapture(video_filename)
ret, frame = cap.read()
if not ret:
    raise Exception(f"failed to load the video {video_filename}")

height, width, channels = frame.shape

if sound_filename:
    import pygame
    pygame.mixer.init()
    pygame.mixer.music.load(sound_filename)
    pygame.mixer.music.play()

startTime = time.time()
currentFrameIndex: int = 0

def getShift() -> float:
    return (time.time() - startTime) - currentFrameIndex * (1/targetFPS)

cv2.imshow("frame", frame)
clear_screen()
lastRender = None

while True:
    currentFrameIndex += 1
    lastRender = time.time()
    ret, frame = cap.read()

    if not ret: # if reached the end then break
        break

    frame_ref = cv2.resize(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),(reference_resolution[0], reference_resolution[1]),interpolation = cv2.INTER_NEAREST) # for the reference video
    frame1 = cv2.resize(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),(sizeX,sizeY),interpolation = cv2.INTER_NEAREST) # bf code
    frame2 = cv2.resize(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),(sizeX2,sizeY2),interpolation = cv2.INTER_NEAREST) # bf output

    # generate instructions and caluclate average lightness/value
    pixels = frame2.flatten().tolist() # turn 2D array to 1D array
    out = []
    out.append("" + num_to_bf(ord(' ')) + ">" + num_to_bf(ord('#')) + ">>>" + num_to_bf(ord('\n')) + "<<")
    lastValue = 0
    streak = 0
    i = 0
    for y in listY2:
        for x in listX2:
            value = pixels[i]
            i += 1
            if streak == 255:
                if lastValue == 0:
                    out.append("-[<<.>>-]")
                else:
                    out.append("-[<.>-]")
                streak = 0
            if value >= 128:
                value = 1
            else:
                value = 0
            if value == lastValue:
                streak += 1
            else:
                if lastValue == 0:
                    if streak > 22:
                        out.append(num_to_bf(streak) + "[<<.>>-]")
                    else:
                        out.append("<<" + ("." * streak) + ">>")
                else:
                    if streak > 22:
                        out.append(num_to_bf(streak) + "[<.>-]")
                    else:
                        out.append("<" + ("." * streak) + ">")
                lastValue = value
                streak = 1
        if streak > 0:
            if lastValue == 0:
                if streak > 22:
                    out.append(num_to_bf(streak) + "[<<.>>-]")
                else:
                    out.append("<<" + ("." * streak) + ">>")
            else:
                if streak > 22:
                    out.append(num_to_bf(streak) + "[<.>-]")
                else:
                    out.append("<" + ("." * streak) + ">")
        streak = 0
        out.append(">>.<<")
    text = "".join(out) # join everything together

    # remove redundant operations (if any)
    while True:
        text_next = text.replace("><","").replace("<>","")
        if text_next == text:
            break
        text = text_next

    text = text + "." # print extra newline? I forgot.

    # check if flipping colors is necessary
    white_count = 0
    for y in listY:
        for x in listX:
            if frame1[y][x] >= 128:
                white_count += 1
    flip = len(text) > white_count

    if flip:
        white_count = sizeX * sizeY - white_count

    # sprinkle noop operations, prioritizing both beauty and speed
    while len(text) < white_count:
        if len(text) < white_count:
            text = text.replace(".", ".?", count = white_count - len(text))
        if len(text) < white_count:
            text = text.replace("]", "]?", count = white_count - len(text))

    # format
    i = 0
    out = []
    for y in listY:
        for x in listX:
            value = frame1[y][x]
            if flip:
                value = 255 - value
            if value >= 128:
                out.append(text[i])
                i += 1
            else:
                out.append(" ")
        out.append("\n")

    if i < len(text):
        raise Exception("Invalid state. Resolution is probably not good. (flip=" + str(flip) + ", i=" + str(i) + ", len(text)=" + str(len(text)) + ")")

    text = "".join(out)

    # print frame
    cv2.imshow("frame", frame_ref) # show the reference frame
    print("\33[H" + text, end = (" " * sizeX * 2 + "\n"))
    bf.run(text, "", True)

    # display estimated FPS
    dt = max(time.time() - lastRender, 0.0001)
    fps = (fps * 3 + 1/dt) / 4 # FPS of "frame to bf" conversion, not the real FPS
    cv2.setWindowTitle("frame","Estimated FPS : " + str(int(fps))) # show FPS

    # handle input
    if cv2.waitKey(1) == ord("q"): # exit if "q" is pressed
        break

    # timing sync
    shift = getShift()
    if shift > 2/targetFPS: # if more than 2 frames behind the schedule
         for step in range(int(shift * targetFPS + .5)): # magic formula to calculate how many frames need to be skipped
            cap.read() # skip frame
            currentFrameIndex += 1
    else:
        while getShift() < (-1/fps): # more important magic formula to wait for the next frame
            pass

cap.release()
cv2.destroyAllWindows()

input("Press ENTER to exit...")
