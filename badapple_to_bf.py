import time
import cv2
import bf

type Resolution = tuple[int, int]

#==[CONFIG]====================================================================
# WARNING: Make sure to calibrate the resolutionss properly for your terminal!
REFERENCE_RESOLUTION: Resolution = (320, 240) # Resolution of the reference
CODE_RESOLUTION: Resolution = (200, 80) # Resolution of the brainfuck code
OUT_RESOLUTION: Resolution = (50, 20) # Resolution of the output of the code
# WARNING: `target_fps` must be equal to the framerate of the input video!
TARGET_FPS: float = 30.0
VIDEO_FILENAME: str = "badapple.mp4"
SOUND_FILENAME: str = "badapple.mp3" # make it empty ("") to disable sound
#==============================================================================

number_cache: dict[int, str] = {}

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

def init_cache() -> None:
    for i in range(256):
        num_to_bf(i)

def clear_and_home() -> None:
    print("\033[2J\033[H")

def play(video_filename: str,
         target_fps: float,
         code_resolution: Resolution,
         out_resolution: Resolution,
         reference_resolution: Resolution,
         sound_filename: str = "") -> None:
    sizeX = code_resolution[0]
    sizeY = code_resolution[1]
    sizeX2 = out_resolution[0]
    sizeY2 = out_resolution[1]
    listY = [y for y in range(sizeY)]
    listX = [x for x in range(sizeX)]
    listY2 = [y for y in range(sizeY2)]
    listX2 = [x for x in range(sizeX2)]
    fps = target_fps

    init_cache()
    clear_and_home()

    video_capture = cv2.VideoCapture(video_filename)
    ret, frame = video_capture.read()
    if not ret:
        raise Exception(f"failed to load the video {video_filename}")

    height, width, channels = frame.shape[:3]

    if sound_filename:
        try:
            import pygame
            pygame.mixer.init()
            pygame.mixer.music.load(sound_filename)
            pygame.mixer.music.play()
        except:
            pass

    start_time: float = time.time()
    current_frame_index: int = 0

    def get_shift() -> float:
        return (time.time() - start_time) - current_frame_index * (1/target_fps)

    cv2.imshow("frame", frame)
    clear_screen()
    last_render_time: float = time.time()

    while True:
        current_frame_index += 1
        last_render_time = time.time()
        ret, frame = video_capture.read()

        if not ret: # if reached the end then break
            break

        frame_ref = cv2.resize(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),(reference_resolution[0], reference_resolution[1]),interpolation = cv2.INTER_NEAREST) # for the reference video
        frame1 = cv2.resize(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),(sizeX,sizeY),interpolation = cv2.INTER_NEAREST) # bf code
        frame2 = cv2.resize(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),(sizeX2,sizeY2),interpolation = cv2.INTER_NEAREST) # bf output

        # Generate instructions and caluclate average lightness/value
        pixels = frame2.flatten().tolist() # Turn 2D array to 1D array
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
        text = "".join(out) # Join everything together

        # Remove redundant operations
        while True:
            text_next = text.replace("><","").replace("<>","")
            if text_next == text:
                break
            text = text_next

        # Check if flipping colours is necessary
        white_count = 0
        for y in listY:
            for x in listX:
                if frame1[y][x] >= 128:
                    white_count += 1
        flip = len(text) > white_count

        # Update white_count if flipped
        if flip:
            white_count = sizeX * sizeY - white_count

        # Sprinkle noop operations, prioritizing both beauty and speed
        while len(text) < white_count:
            if len(text) < white_count:
                text = text.replace(".", ".?", count = white_count - len(text))
            if len(text) < white_count:
                text = text.replace("]", "]?", count = white_count - len(text))

        # Reshape the code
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

        # Validate
        if i < len(text):
            raise Exception(f"Invalid state. Resolution is probably not good. (flip={flip}, i={i}, len(text)={len(text)})")

        text = "".join(out)

        # Print the frame
        cv2.imshow("frame", frame_ref) # show the reference frame
        print("\33[H" + text, end = (" " * sizeX * 2 + "\n"))
        bf.run(text, "", True)

        # Display estimated FPS
        dt = max(time.time() - last_render_time, 0.0001)
        fps = (fps * 3 + 1/dt) / 4 # Smoothed FPS
        cv2.setWindowTitle("frame", "Estimated FPS : " + str(int(fps))) # show FPS

        # Handle input
        if cv2.waitKey(1) == ord("q"): # exit if "q" is pressed
            break

        # Timing sync
        shift = get_shift()
        if shift > 2/target_fps: # if more than 2 frames behind the schedule
            for step in range(int(shift * target_fps + .5)): # magic formula to calculate how many frames need to be skipped
                video_capture.read() # skip frame
                current_frame_index += 1
        else:
            # Wait for the next frame
            while get_shift() < (-1/fps):
                pass

    video_capture.release()
    cv2.destroyAllWindows()
    cv2.waitKey(1)

    try:
        pygame.mixer.quit()
    except:
        pass

def main() -> None:
    play(
        VIDEO_FILENAME,
        TARGET_FPS,
        CODE_RESOLUTION,
        OUT_RESOLUTION,
        REFERENCE_RESOLUTION,
        SOUND_FILENAME
    )

if __name__ == "__main__":
    main()
