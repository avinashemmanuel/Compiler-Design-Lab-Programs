from collections import deque
END = "$"
class SlrParser:
    def __init__(self):
        # Grammar productions
        self.productions = [
            ("S'", ["S"]),
            ("S", ["C", "C"]),
            ("C", ["c", "C"]),
            ("C", ["d"])
        ]
        self.nonterminals = {"S'", "S", "C"}
        self.terminals = {"c", "d", END}
        self.first = {}
        self.follow = {}
        self.states = []
        self.go = []
        self.action = []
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
                    for value in self.first[symbol]:
                        if value != "epsilon":
                            if value not in self.first[lhs]:
                                self.first[lhs].add(value)
                                changed = True
                    if "epsilon" not in self.first[symbol]:
                        nullable = False
                        break
                if nullable and "epsilon" not in self.first[lhs]:
                    self.first[lhs].add("epsilon")
                    changed = True
    # Build FOLLOW sets
    def buildFollow(self):
        for symbol in self.nonterminals:
            self.follow[symbol] = set()
        self.follow["S'"].add(END)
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
    # Closure operation
    def closure(self, items):
        items = set(items)
        queue = deque(items)
        while queue:
            production_index, dot = queue.popleft()
            lhs, rhs = self.productions[production_index]
            if dot >= len(rhs):
                continue
            next_symbol = rhs[dot]
            if not self.isNonterminal(next_symbol):
                continue
            for i, (prod_lhs, prod_rhs) in enumerate(self.productions):
                if prod_lhs == next_symbol:
                    added = (i, 0)
                    if added not in items:
                        items.add(added)
                        queue.append(added)
        return frozenset(items)
    # GOTO operation
    def gotoState(self, state, symbol):
        moved = set()
        for production_index, dot in state:
            lhs, rhs = self.productions[production_index]
            if dot < len(rhs) and rhs[dot] == symbol:
                moved.add((production_index, dot + 1))
        if not moved:
            return frozenset()
        return self.closure(moved)
    # Get symbols from a state
    def getSymbols(self, state):
        result = set()
        for production_index, dot in state:
            lhs, rhs = self.productions[production_index]
            if dot < len(rhs):
                result.add(rhs[dot])
        return result
    # Find existing state
    def findState(self, target):
        for i, state in enumerate(self.states):
            if state == target:
                return i
        return -1
    # Add ACTION entry
    def addAction(self, state, symbol, action_value):
        if symbol in self.action[state]:
            old = self.action[state][symbol]
            if old != action_value:
                raise Exception(
                    "Grammar is not SLR(1): conflict in state "
                    + str(state) + " on " + symbol
                )
        self.action[state][symbol] = action_value
    # Build SLR(1) parsing table
    def build(self):
        self.buildFirst()
        self.buildFollow()
        initial = self.closure({(0, 0)})
        self.states.append(initial)
        self.go.append({})
        queue = deque([0])
        # Generate LR(0) states
        while queue:
            current = queue.popleft()
            for symbol in sorted(self.getSymbols(self.states[current])):
                target = self.gotoState(
                    self.states[current], symbol
                )
                to = self.findState(target)
                if to < 0:
                    to = len(self.states)
                    self.states.append(target)
                    self.go.append({})
                    queue.append(to)
                self.go[current][symbol] = to
        # Build ACTION and GOTO tables
        self.action = [{} for _ in self.states]
        for i, state in enumerate(self.states):
            for production_index, dot in state:
                lhs, rhs = self.productions[production_index]
                if dot == len(rhs):
                    if production_index == 0:
                        self.addAction(i, END, ("a", 0))
                    else:
                        for look in self.follow[lhs]:
                            self.addAction(
                                i, look, ("r", production_index)
                            )
            for symbol, to in self.go[i].items():
                if not self.isNonterminal(symbol):
                    self.addAction(i, symbol, ("s", to))
    # Parse input string
    def parse(self, input_tokens):
        symbols = input_tokens + [END]
        stateStack = [0]
        symbolStack = []
        position = 0
        while position < len(symbols):
            state = stateStack[-1]
            look = symbols[position]
            entry = self.action[state].get(look)
            if entry is None:
                print(
                    'Syntax error: unexpected "' + look +
                    '" in state ' + str(state)
                )
                return False
            action_type, value = entry
            # SHIFT operation
            if action_type == "s":
                symbolStack.append(look)
                stateStack.append(value)
                position += 1
            # REDUCE operation
            elif action_type == "r":
                lhs, rhs = self.productions[value]
                for _ in range(len(rhs)):
                    symbolStack.pop()
                    stateStack.pop()
                symbolStack.append(lhs)
                next_state = self.go[stateStack[-1]][lhs]
                stateStack.append(next_state)
            # ACCEPT operation
            else:
                print("Accepted.")
                return True
        return False
    # Print SLR(1) states
    def printStates(self):
        print("SLR(1) states:")
        for i, state in enumerate(self.states):
            print("\nState", i)
            for production_index, dot in sorted(state):
                lhs, rhs = self.productions[production_index]
                output = lhs + " ->"
                for d in range(len(rhs) + 1):
                    if d == dot:
                        output += " ."
                    if d < len(rhs):
                        output += " " + rhs[d]
                print(" ", output)
# Main Program
parser = SlrParser()
try:
    parser.build()
    # Hardcoded input
    input_string = "ccdd"
    input_tokens = list(input_string)
    print("Input String:", input_string)
    parser.printStates()
    print("\nParsing Result:")
    parser.parse(input_tokens)
except Exception as error:
    print(error)