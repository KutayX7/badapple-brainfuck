import time

def run(s: str, i: str|None = None, fast: bool = False) -> None:
    tape = [0] * 30000
    ptr = 0
    p = 0
    loops = []
    o_buffer = ""
    i_buffer = ""
    if i != None:
        i_buffer = i_buffer + i
    else:
        i_buffer = i_buffer + input("Input : ")
    loop = 0
    while p < len(s):
        op = s[p]
        if op == ".":
            chx = tape[ptr]
            ch = chr(chx)
            if chx == 0 or chx == 255:
                tape[ptr] = 0
                break
            if (fast == False) and (loop == 0):
                print(o_buffer + ch, end = "", flush = False)
                o_buffer = ""
            else:
                o_buffer = o_buffer + ch
        elif op == ">":
            ptr = (ptr + 1) % 30000
        elif op == "<":
            ptr = (ptr - 1) % 30000
        elif op == "+":
            tape[ptr] = (tape[ptr] + 1) % 256
        elif op == "-":
            tape[ptr] = (tape[ptr] - 1) % 256
        elif op == "[":
            if tape[ptr] == 0:
                c = 1
                p2 = p
                p += 1
                while True:
                    op2 = s[p]
                    if p >= len(s):
                        print("\033[1;31m\n Error : [] does not match at index : ", end = "")
                        print(p2, end = "")
                        print("\033[0m")
                        quit()
                    if op2 == "[":
                        c += 1
                    elif op2 == "]":
                        c -= 1
                    if c == 0:
                        if (fast == False) and (len(o_buffer) > 0):
                            print(o_buffer, end = "", flush = False)
                            o_buffer = ""
                        break
                    p += 1
            else:
                loop += 1
                loops.append(p)
        elif op == "]":
            p = loops.pop() - 1
            loop -= 1
        elif op == ",":
            if len(i_buffer) > 0:
                tape[ptr] = ord(i_buffer[0])
                i_buffer = i_buffer[1:]
            else:
                tape[ptr] = 0
        p += 1
    print(o_buffer, end = "\n")

if __name__ == "__main__":
    s = ""
    while True:
        s2 = input()
        if s2:
            s = s + s2
        else:
            break
    run(s)
