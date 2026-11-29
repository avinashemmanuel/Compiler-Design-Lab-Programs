END = "$"
class Ll1Parser:
    def __init__(self):
        self.productions = [
            ("S", ["C", "C"]),
            ("C", ["c", "C"]),
            ("C", ["d"])
        ]
        self.nonterminals = {"S", "C"}
        self.terminals = {"c", "d", END}
        self.first = {}
        self.follow = {}
        self.table = {}
    def isNonterminal(self, symbol):
        return symbol in self.nonterminals
    # Build FIRST sets
    def buildFirst(self):
        for symbol in self.nonterminals:
            self.first[symbol] = set()
        for symbol in self.terminals:
            if symbol != END:
                self.first[symbol] = {symbol}
        changed = True
        while changed:
            changed = False
            for lhs, rhs in self.productions:
                nullable = True
                for symbol in rhs:
                    for value in self.first.get(symbol, set()):
                        if value != "epsilon":
                            if value not in self.first[lhs]:
                                self.first[lhs].add(value)
                                changed = True
                    if "epsilon" not in self.first.get(symbol, set()):
                        nullable = False
                        break
                if nullable and "epsilon" not in self.first[lhs]:
                    self.first[lhs].add("epsilon")
                    changed = True
    # Build FOLLOW sets
    def buildFollow(self):
        for symbol in self.nonterminals:
            self.follow[symbol] = set()
        self.follow["S"].add(END)
        changed = True
        while changed:
            changed = False
            for lhs, rhs in self.productions:
                for i, symbol in enumerate(rhs):
                    if not self.isNonterminal(symbol):
                        continue
                    trailing = set()
                    nullable = True
                    for next_symbol in rhs[i + 1:]:
                        for value in self.first[next_symbol]:
                            if value != "epsilon":
                                trailing.add(value)
                        if "epsilon" not in self.first[next_symbol]:
                            nullable = False
                            break
                    if nullable:
                        trailing.update(self.follow[lhs])
                    for value in trailing:
                        if value not in self.follow[symbol]:
                            self.follow[symbol].add(value)
                            changed = True
    # Calculate FIRST of a production
    def firstOf(self, rhs):
        result = set()
        for symbol in rhs:
            for value in self.first[symbol]:
                if value != "epsilon":
                    result.add(value)
            if "epsilon" not in self.first[symbol]:
                return result
        result.add("epsilon")
        return result
    # Add entry to parsing table
    def addEntry(self, lhs, lookahead, productionIndex):
        key = (lhs, lookahead)
        if key in self.table:
            if self.table[key] != productionIndex:
                raise Exception(
                    "Grammar is not LL(1): table conflict for "
                    + lhs + " on " + lookahead
                )
        self.table[key] = productionIndex
    # Build LL(1) parsing table
    def build(self):
        self.buildFirst()
        self.buildFollow()
        for i, (lhs, rhs) in enumerate(self.productions):
            rhsFirst = self.firstOf(rhs)
            for lookahead in rhsFirst:
                if lookahead != "epsilon":
                    self.addEntry(lhs, lookahead, i)
            if "epsilon" in rhsFirst:
                for lookahead in self.follow[lhs]:
                    self.addEntry(lhs, lookahead, i)
    # Parse input string
    def parse(self, input_tokens):
        tokens = input_tokens + [END]
        stack = [END, "S"]
        position = 0
        while stack:
            top = stack[-1]
            lookahead = tokens[position]
            # Check end marker
            if top == END:
                if lookahead == END:
                    print("Accepted.")
                    return True
                print(
                    'Syntax error: unexpected "' +
                    lookahead + '" after end of parse'
                )
                return False
            # Match terminal
            if not self.isNonterminal(top):
                if top == lookahead:
                    stack.pop()
                    position += 1
                else:
                    print(
                        'Syntax error: expected "' + top +
                        '", found "' + lookahead + '"'
                    )
                    return False
                continue
            # Check parsing table
            key = (top, lookahead)
            if key not in self.table:
                print(
                    'Syntax error: no production for ' +
                    top + ' on "' + lookahead + '"'
                )
                return False
            # Apply production
            stack.pop()
            production = self.productions[self.table[key]]
            for symbol in reversed(production[1]):
                if symbol != "epsilon":
                    stack.append(symbol)
        return False
    # Print LL(1) parsing table
    def printTable(self):
        print("LL(1) parsing table:")
        for (lhs, lookahead), index in sorted(self.table.items()):
            rhs = " ".join(self.productions[index][1])
            print(
                "  M[" + lhs + ", " + lookahead +
                "] = " + lhs + " -> " + rhs
            )
# Main Program
parser = Ll1Parser()
try:
    parser.build()
    # Hardcoded input
    input_string = "ccdd"
    input_tokens = list(input_string)
    print("Input String:", input_string)
    parser.printTable()
    print("\nParsing Result:")
    parser.parse(input_tokens)
except Exception as error:
    print(error)