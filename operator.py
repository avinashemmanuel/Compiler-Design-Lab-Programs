class OperatorPrecedenceParser:
    def __init__(self):
        self.productions = [
            ["E", "+", "E"],
            ["E", "*", "E"],
            ["(", "E", ")"],
            ["id"]
        ]
        self.relation = {}
        self.setRelations("$", ["id", "+", "*", "("], "<")
        self.setRelation("$", "$", "=")
        self.setRelations("+", ["id", "(", "*"], "<")
        self.setRelations("+", ["+", ")"], ">")
        self.setRelation("+", "$", ">")
        self.setRelations("*", ["id", "("], "<")
        self.setRelations("*", ["+", "*", ")"], ">")
        self.setRelation("*", "$", ">")
        self.setRelations("(", ["id", "+", "*", "("], "<")
        self.setRelation("(", ")", "=")
        self.setRelations(")", ["+", "*", ")", "$"], ">")
        self.setRelations("id", ["+", "*", ")", "$"], ">")
    # Set precedence relation
    def setRelation(self, left, right, rel):
        key = (left, right)
        if key in self.relation and self.relation[key] != rel:
            raise Exception(
                "Precedence-table conflict for "
                + left + " and " + right
            )
        self.relation[key] = rel
    def setRelations(self, left, rights, rel):
        for right in rights:
            self.setRelation(left, right, rel)
    # Find rightmost terminal in stack
    def rightmostTerminal(self, stack, before):
        for i in range(before - 1, -1, -1):
            if stack[i] != "E":
                return i
        return -1
    # Tokenize input
    def tokenize(self, text):
        tokens = []
        i = 0
        while i < len(text):
            if text[i].isspace():
                i += 1
            elif text[i].isalnum() or text[i] == "_":
                while i < len(text) and (
                    text[i].isalnum() or text[i] == "_"
                ):
                    i += 1
                tokens.append("id")
            else:
                tokens.append(text[i])
                i += 1
        return tokens
    # Parse input
    def parse(self, input_tokens):
        tokens = input_tokens + ["$"]
        stack = ["$"]
        pos = 0
        while pos < len(tokens):
            lookahead = tokens[pos]
            terminalIndex = self.rightmostTerminal(
                stack, len(stack)
            )
            if terminalIndex < 0:
                print("Syntax error: invalid stack")
                return False
            topTerminal = stack[terminalIndex]
            # Check acceptance
            if stack == ["$", "E"] and lookahead == "$":
                print("Accepted.")
                return True
            # Find precedence relation
            rel = self.relation.get(
                (topTerminal, lookahead)
            )
            if rel is None:
                print(
                    "Syntax error: no precedence relation between",
                    topTerminal, "and", lookahead
                )
                return False
            # SHIFT operation
            if rel == "<" or rel == "=":
                if lookahead == "$":
                    print("Syntax error: unexpected end of input")
                    return False
                stack.append(lookahead)
                pos += 1
                continue
            # REDUCE operation
            currentTerminal = terminalIndex
            start = -1
            while currentTerminal > 0:
                previousTerminal = self.rightmostTerminal(
                    stack, currentTerminal
                )
                if previousTerminal < 0:
                    break
                boundary = self.relation.get(
                    (stack[previousTerminal],
                     stack[currentTerminal])
                )
                if boundary is None:
                    print("Syntax error: invalid handle boundary")
                    return False
                if boundary == "<":
                    start = previousTerminal + 1
                    break
                currentTerminal = previousTerminal
            if start < 0:
                print("Syntax error: could not find handle boundary")
                return False
            handle = stack[start:]
            reduced = False
            for production in self.productions:
                if production == handle:
                    stack = stack[:start]
                    stack.append("E")
                    reduced = True
                    break
            if not reduced:
                print("Syntax error: invalid handle")
                return False
        return False
# Main Program
parser = OperatorPrecedenceParser()
# Hardcoded input
input_string = "id + id * id"
print("Input String:", input_string)
tokens = parser.tokenize(input_string)
parser.parse(tokens)