
# Recursive Descent Parser

class RecursiveDescentParser:

    def __init__(self, tokens):
        self.tokens = tokens + ["$"]
        self.position = 0

    def lookahead(self):
        return self.tokens[self.position]

    def match(self, expected):
        if self.lookahead() == expected:
            self.position += 1
            return True
        return False

    def error(self, message):
        raise Exception(message + ' at "' + self.lookahead() + '"')

    # E -> T E'
    def parseExpression(self):
        self.parseTerm()
        self.parseExpressionPrime()

    # E' -> + T E' | epsilon
    def parseExpressionPrime(self):
        if self.match("+"):
            self.parseTerm()
            self.parseExpressionPrime()

    # T -> F T'
    def parseTerm(self):
        self.parseFactor()
        self.parseTermPrime()

    # T' -> * F T' | epsilon
    def parseTermPrime(self):
        if self.match("*"):
            self.parseFactor()
            self.parseTermPrime()

    # F -> id | (E)
    def parseFactor(self):

        if self.match("id"):
            return

        if self.match("("):
            self.parseExpression()

            if not self.match(")"):
                self.error('Syntax error: expected ")"')

            return

        self.error('Syntax error: expected identifier or "("')

    def parse(self):
        try:
            self.parseExpression()

            if self.lookahead() != "$":
                self.error("Syntax error: unexpected input")

            print("Accepted.")
            return True

        except Exception as error:
            print(error)
            print("Rejected.")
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

parser = RecursiveDescentParser(tokens)

parser.parse()
