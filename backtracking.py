
# Backtracking Recursive Descent Parser

class BacktrackingParser:

    def __init__(self, tokens):
        self.tokens = tokens + ["$"]

    # E -> T + E | T
    def parseExpression(self, position):
        original = position

        # First alternative: T + E
        trial = original
        new_pos = self.parseTerm(trial)

        if new_pos is not None and new_pos < len(self.tokens) and self.tokens[new_pos] == "+":
            new_pos += 1
            result = self.parseExpression(new_pos)

            if result is not None:
                return result

        # Backtracking: Second alternative T
        trial = original
        result = self.parseTerm(trial)

        if result is not None:
            return result

        return None

    # T -> F * T | F
    def parseTerm(self, position):
        original = position

        # First alternative: F * T
        trial = original
        new_pos = self.parseFactor(trial)

        if new_pos is not None and new_pos < len(self.tokens) and self.tokens[new_pos] == "*":
            new_pos += 1
            result = self.parseTerm(new_pos)

            if result is not None:
                return result

        # Backtracking: Second alternative F
        trial = original
        result = self.parseFactor(trial)

        if result is not None:
            return result

        return None

    # F -> id | (E)
    def parseFactor(self, position):

        # First alternative: id
        if position < len(self.tokens) and self.tokens[position] == "id":
            return position + 1

        # Second alternative: (E)
        trial = position

        if trial < len(self.tokens) and self.tokens[trial] == "(":
            trial += 1

            result = self.parseExpression(trial)

            if result is not None and result < len(self.tokens) and self.tokens[result] == ")":
                return result + 1

        return None

    # Main parsing function
    def parse(self):
        finalPosition = self.parseExpression(0)

        if finalPosition is not None and self.tokens[finalPosition] == "$":
            print("Accepted.")
            return True
        else:
            print("Syntax error: unable to parse input")
            return False


# Tokenizer
def tokenize(text):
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


# Main Program
input_string = "id + id * (id)"

print("Input String:", input_string)

tokens = tokenize(input_string)

parser = BacktrackingParser(tokens)
parser.parse()
