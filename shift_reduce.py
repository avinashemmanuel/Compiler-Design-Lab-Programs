END = "$"
class ShiftReduceParser:
    def __init__(self):
        # Grammar productions
        self.productions = [
            ("S", ["E"]),
            ("E", ["E", "+", "T"]),
            ("E", ["T"]),
            ("T", ["T", "*", "F"]),
            ("T", ["F"]),
            ("F", ["id"]),
            ("F", ["(", "E", ")"])
        ]
        self.action = {}
        self.go = {}
    # Set ACTION entry
    def setAction(self, state, lookahead, action_type, value):
        self.action[(state, lookahead)] = (action_type, value)
    def setShift(self, state, lookahead, next_state):
        self.setAction(state, lookahead, "s", next_state)
    def setReduce(self, state, lookahead, production):
        self.setAction(state, lookahead, "r", production)
    # Set GOTO entry
    def setGoto(self, state, lhs, next_state):
        self.go[(state, lhs)] = next_state
    # Build parsing table
    def buildTable(self):
        # State 0
        self.setShift(0, "id", 5)
        self.setShift(0, "(", 2)
        self.setGoto(0, "E", 1)
        self.setGoto(0, "T", 4)
        self.setGoto(0, "F", 3)
        # State 1
        self.setShift(1, "+", 6)
        self.setAction(1, END, "a", 0)
        # State 2
        self.setShift(2, "id", 5)
        self.setShift(2, "(", 2)
        self.setGoto(2, "E", 7)
        self.setGoto(2, "T", 4)
        self.setGoto(2, "F", 3)
        # State 3
        self.setReduce(3, "+", 4)
        self.setReduce(3, "*", 4)
        self.setReduce(3, ")", 4)
        self.setReduce(3, END, 4)
        # State 4
        self.setShift(4, "*", 8)
        self.setReduce(4, "+", 2)
        self.setReduce(4, ")", 2)
        self.setReduce(4, END, 2)
        # State 5
        self.setReduce(5, "+", 5)
        self.setReduce(5, "*", 5)
        self.setReduce(5, ")", 5)
        self.setReduce(5, END, 5)
        # State 6
        self.setShift(6, "id", 5)
        self.setShift(6, "(", 2)
        self.setGoto(6, "T", 9)
        self.setGoto(6, "F", 3)
        # State 7
        self.setShift(7, "+", 6)
        self.setShift(7, ")", 10)
        # State 8
        self.setShift(8, "id", 5)
        self.setShift(8, "(", 2)
        self.setGoto(8, "F", 11)
        # State 9
        self.setShift(9, "*", 8)
        self.setReduce(9, "+", 1)
        self.setReduce(9, ")", 1)
        self.setReduce(9, END, 1)
        # State 10
        self.setReduce(10, "+", 6)
        self.setReduce(10, "*", 6)
        self.setReduce(10, ")", 6)
        self.setReduce(10, END, 6)
        # State 11
        self.setReduce(11, "+", 3)
        self.setReduce(11, "*", 3)
        self.setReduce(11, ")", 3)
        self.setReduce(11, END, 3)
    def build(self):
        self.buildTable()
    # Parse input
    def parse(self, input_tokens):
        tokens = input_tokens + [END]
        symbolStack = []
        stateStack = [0]
        position = 0
        while position < len(tokens):
            state = stateStack[-1]
            lookahead = tokens[position]
            entry = self.action.get((state, lookahead))
            if entry is None:
                print(
                    'Syntax error: unexpected "' + lookahead +
                    '" in state ' + str(state)
                )
                return False
            action_type, value = entry
            # SHIFT operation
            if action_type == "s":
                symbolStack.append(lookahead)
                stateStack.append(value)
                position += 1
            # REDUCE operation
            elif action_type == "r":
                lhs, rhs = self.productions[value]
                for _ in range(len(rhs)):
                    symbolStack.pop()
                    stateStack.pop()
                symbolStack.append(lhs)
                next_state = self.go.get(
                    (stateStack[-1], lhs)
                )
                if next_state is None:
                    print("Syntax error: missing goto for", lhs)
                    return False
                stateStack.append(next_state)
            # ACCEPT operation
            else:
                print("Accepted.")
                return True
        print("Syntax error: unexpected end of input")
        return False
    # Tokenize input
    @staticmethod
    def tokenize(text):
        result = []
        i = 0
        while i < len(text):
            if text[i].isspace():
                i += 1
            elif text[i].isalnum() or text[i] == "_":
                while i < len(text) and (
                    text[i].isalnum() or text[i] == "_"
                ):
                    i += 1
                result.append("id")
            else:
                result.append(text[i])
                i += 1
        return result
# Main Program
parser = ShiftReduceParser()
parser.build()
# Hardcoded input
input_string = "id + id * (id)"
print("Input String:", input_string)
tokens = parser.tokenize(input_string)
parser.parse(tokens)