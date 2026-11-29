from collections import deque
END = "$"
class ClrParser:
    def __init__(self):
        self.pr = [
            ("S'", ["S"]),
            ("S", ["C", "C"]),
            ("C", ["c", "C"]),
            ("C", ["d"])
        ]
        self.nt = {"S'", "S", "C"}
        self.term = {"c", "d", END}
        self.first = {}
        self.states = []
        self.go = []
        self.action = []
    def isNt(self, symbol):
        return symbol in self.nt
    # Calculate FIRST sets
    def buildFirst(self):
        for x in self.nt:
            self.first[x] = set()
        for x in self.term:
            if x != END:
                self.first[x] = {x}
        changed = True
        while changed:
            changed = False
            for lhs, rhs in self.pr:
                nullable = True
                for x in rhs:
                    for y in self.first.get(x, set()):
                        if y != "epsilon":
                            if y not in self.first[lhs]:
                                self.first[lhs].add(y)
                                changed = True
                    if "epsilon" not in self.first.get(x, set()):
                        nullable = False
                        break
                if nullable and "epsilon" not in self.first[lhs]:
                    self.first[lhs].add("epsilon")
                    changed = True
    # Calculate FIRST of suffix
    def firstSuffix(self, rhs, begin, look):
        result = set()
        for i in range(begin, len(rhs)):
            x = rhs[i]
            if not self.isNt(x):
                result.add(x)
                return result
            for y in self.first[x]:
                if y != "epsilon":
                    result.add(y)
            if "epsilon" not in self.first[x]:
                return result
        result.add(look)
        return result
    # Closure operation
    def closure(self, items):
        items = set(items)
        q = deque(items)
        while q:
            p, dot, look = q.popleft()
            lhs, rhs = self.pr[p]
            if dot >= len(rhs):
                continue
            next_symbol = rhs[dot]
            if not self.isNt(next_symbol):
                continue
            looks = self.firstSuffix(rhs, dot + 1, look)
            for i, (prod_lhs, prod_rhs) in enumerate(self.pr):
                if prod_lhs == next_symbol:
                    for l in looks:
                        added = (i, 0, l)
                        if added not in items:
                            items.add(added)
                            q.append(added)
        return frozenset(items)
    # GOTO operation
    def gotoState(self, state, symbol):
        moved = set()
        for p, dot, look in state:
            lhs, rhs = self.pr[p]
            if dot < len(rhs) and rhs[dot] == symbol:
                moved.add((p, dot + 1, look))
        if not moved:
            return frozenset()
        return self.closure(moved)
    # Get symbols from a state
    def getSymbols(self, state):
        result = set()
        for p, dot, look in state:
            lhs, rhs = self.pr[p]
            if dot < len(rhs):
                result.add(rhs[dot])
        return result
    # Find an existing state
    def findState(self, target):
        for i, state in enumerate(self.states):
            if state == target:
                return i
        return -1
    # Add ACTION entry
    def addAction(self, state, symbol, action):
        if symbol in self.action[state]:
            old = self.action[state][symbol]
            if old != action:
                raise Exception(
                    "Grammar is not CLR(1): conflict in state "
                    + str(state) + " on " + symbol
                )
        self.action[state][symbol] = action
    # Construct CLR(1) states and parsing tables
    def build(self):
        self.buildFirst()
        initial = self.closure({(0, 0, END)})
        self.states.append(initial)
        self.go.append({})
        q = deque([0])
        while q:
            current = q.popleft()
            for symbol in sorted(self.getSymbols(self.states[current])):
                target = self.gotoState(
                    self.states[current], symbol
                )
                to = self.findState(target)
                if to < 0:
                    to = len(self.states)
                    self.states.append(target)
                    self.go.append({})
                    q.append(to)
                self.go[current][symbol] = to
        # Build ACTION table
        self.action = [{} for _ in self.states]
        for i, state in enumerate(self.states):
            for p, dot, look in state:
                lhs, rhs = self.pr[p]
                if dot == len(rhs):
                    if p == 0:
                        self.addAction(i, look, ("a", 0))
                    else:
                        self.addAction(i, look, ("r", p))
            for symbol, to in self.go[i].items():
                if not self.isNt(symbol):
                    self.addAction(i, symbol, ("s", to))
    # Parse input string
    def parse(self, input_tokens):
        symbols = input_tokens + [END]
        stateStack = [0]
        symbolStack = []
        pos = 0
        while pos < len(symbols):
            state = stateStack[-1]
            look = symbols[pos]
            if look not in self.action[state]:
                print(
                    'Syntax error: unexpected "' + look
                    + '" in state ' + str(state)
                )
                return False
            action = self.action[state][look]
            action_type, value = action
            # Shift operation
            if action_type == "s":
                symbolStack.append(look)
                stateStack.append(value)
                pos += 1
            # Reduce operation
            elif action_type == "r":
                lhs, rhs = self.pr[value]
                for _ in range(len(rhs)):
                    symbolStack.pop()
                    stateStack.pop()
                symbolStack.append(lhs)
                next_state = self.go[stateStack[-1]][lhs]
                stateStack.append(next_state)
            # Accept operation
            else:
                print("Accepted.")
                return True
        return False
    # Display CLR(1) states
    def printStates(self):
        print("CLR(1) states:")
        for i, state in enumerate(self.states):
            print("\nState", i)
            for p, dot, look in sorted(state):
                lhs, rhs = self.pr[p]
                output = lhs + " ->"
                for d in range(len(rhs) + 1):
                    if d == dot:
                        output += " ."
                    if d < len(rhs):
                        output += " " + rhs[d]
                print(" ", output + ", " + look)
# Main Program
parser = ClrParser()
try:
    parser.build()
    # Hardcoded input
    input_string = "ccdd"
    input_tokens = list(input_string)
    print("Input String:", input_string)
    parser.printStates()
    print("\nParsing Result:")
    parser.parse(input_tokens)
except Exception as e:
    print(e)
