from aocd import get_data


class AssembunnyComputer:
    def __init__(self, is_part2=False):
        self.registers: dict = {"a": 0, "b": 0, "c": 0, "d": 0}
        if is_part2:
            self.registers["c"] = 1

    def read_arg(self, arg: int | str) -> int:
        """enforce type safety, jankily"""
        if arg.isnumeric() or (arg[0] == "-" and arg[1:].isnumeric()):
            return int(arg)
        elif arg in self.registers:
            return self.registers[arg]
        else:
            raise ValueError(f"Arguments must be integer or 'a'/'b'/'c'/'d', got {arg}")

    def execute_code(self, code: list[str], debug=False):
        line = 0
        while line < len(code):  # enables jumping, terminates if out of bounds
            if debug:
                print(f"Now executing line {line}: {code[line]}")
            args = code[line].split(" ")
            operation = args[0]
            arg1 = args[1]
            if len(args) > 2:
                arg2 = args[2]

            if operation == "cpy":
                self.registers[arg2] = self.read_arg(arg1)

            elif operation == "inc":
                self.registers[arg1] += 1

            elif operation == "dec":
                self.registers[arg1] -= 1

            if operation == "jnz" and self.read_arg(arg1) != 0:
                line = line + self.read_arg(arg2)
            else:
                line += 1


if __name__ == "__main__":
    input = get_data(year=2016, day=12).split("\n")
    c1 = AssembunnyComputer()
    c1.execute_code(input)
    print(f"Part 1 answer: {c1.registers["a"]}")
    print(f"Now doing Part 2... This could take several seconds...")
    c2 = AssembunnyComputer(is_part2=True)
    c2.execute_code(input)
    print(f"Part 2 answer: {c2.registers["a"]}")
