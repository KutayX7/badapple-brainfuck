
def run(code: str, inputs: str|None = None, fast: bool = False) -> None:
    tape: list[int] = [0] * 30000
    tape_pointer: int = 0
    code_pointer: int = 0
    return_stack: list[int] = []
    output_buffer: str = ""
    input_buffer: str = ""
    if inputs == None:
        input_buffer = input_buffer + input("Input : ")
    else:
        input_buffer = input_buffer + inputs
    loop: int = 0
    while code_pointer < len(code):
        op = code[code_pointer]
        if op == ".":
            value = tape[tape_pointer]
            char = chr(value)
            if loop or fast:
                output_buffer = output_buffer + char
            else:
                print(output_buffer + char, end = "", flush = False)
                output_buffer = ""
        elif op == ">":
            tape_pointer = (tape_pointer + 1) % 30000
        elif op == "<":
            tape_pointer = (tape_pointer - 1) % 30000
        elif op == "+":
            tape[tape_pointer] = (tape[tape_pointer] + 1) % 256
        elif op == "-":
            tape[tape_pointer] = (tape[tape_pointer] - 1) % 256
        elif op == "[":
            if tape[tape_pointer] == 0:
                depth = 1
                code_pointer_backup = code_pointer
                code_pointer += 1
                while True:
                    op2 = code[code_pointer]
                    if code_pointer >= len(code):
                        raise Exception(
                            "[ does not have a matching ] at index: "
                            f"{code_pointer_backup}"
                        )
                    if op2 == "[":
                        depth += 1
                    elif op2 == "]":
                        depth -= 1
                    if depth == 0:
                        if output_buffer and not fast:
                            print(output_buffer, end = "", flush = False)
                            output_buffer = ""
                        break
                    code_pointer += 1
            else:
                loop += 1
                return_stack.append(code_pointer)
        elif op == "]":
            code_pointer = return_stack.pop() - 1
            loop -= 1
        elif op == ",":
            if input_buffer:
                tape[tape_pointer] = ord(input_buffer[0])
                input_buffer = input_buffer[1:]
            else:
                tape[tape_pointer] = 0
        code_pointer += 1
    print(output_buffer, end = "\n")

if __name__ == "__main__":
    code: str = ""
    while True:
        s2 = input()
        if s2:
            code = code + s2
        else:
            break
    run(code, None, False)
