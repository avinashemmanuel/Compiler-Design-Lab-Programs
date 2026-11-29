from collections import deque
END = "$"
class Lalr:
    def __init__(self):
        self.pr = [
            ("S'", ["S"]),
            ("S", ["C", "C"]),
            ("C", ["c", "C"]),
            ("C", ["d"])
        ]
        self.nt = {"S'", "S", "C"}
        self.states = []
        self.go = []
        self.action = []
    def isNt(self, symbol):
        return symbol in self.nt
    # FIRST of suffix
    def firstSuffix(self, rhs, begin, look):
        for i in range(begin, len(rhs)):
            if not self.isNt(rhs[i]):
                return {rhs[i]}
            if rhs[i] == "C":
                return {"c", "d"}
        return {look}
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
    # Advance operation
    def advance(self, state, symbol):
        out = set()
        for p, dot, look in state:
            lhs, rhs = self.pr[p]
            if dot < len(rhs) and rhs[dot] == symbol:
                out.add((p, dot + 1, look))
        if not out:
            return frozenset()
        return self.closure(out)
    # Get symbols from state
    def getSymbols(self, state):
        result = set()
        for p, dot, look in state:
            lhs, rhs = self.pr[p]
            if dot < len(rhs):
                result.add(rhs[dot])
        return result
    # Find state
    def findState(self, states, target):
        for i, state in enumerate(states):
            if state == target:
                return i
        return -1
    # Get LR(0) core
    def core(self, state):
        return frozenset(
            (p, dot) for p, dot, look in state
        )
    # Add ACTION entry
    def addAction(self, state, symbol, action):
        if symbol in self.action[state]:
            old = self.action[state][symbol]
            if old != action:
                raise Exception(
                    "Not LALR(1): conflict in state "
                    + str(state) + " on " + symbol
                )
        self.action[state][symbol] = action
    # Build LALR parsing table
    def build(self):
        lr1 = []
        tr = []
        initial = self.closure({(0, 0, END)})
        lr1.append(initial)
        tr.append({})
        q = deque([0])
        # Generate canonical LR(1) states
        while q:
            current = q.popleft()
            for symbol in sorted(self.getSymbols(lr1[current])):
                target = self.advance(lr1[current], symbol)
                to = self.findState(lr1, target)
                if to < 0:
                    to = len(lr1)
                    lr1.append(target)
                    tr.append({})
                    q.append(to)
                tr[current][symbol] = to
        # Merge states with identical LR(0) cores
        coreMap = {}
        for lrState in lr1:
            c = self.core(lrState)
            if c in coreMap:
                n = coreMap[c]
            else:
                n = len(coreMap)
                coreMap[c] = n
                self.states.append(set())
            self.states[n].update(lrState)
        # Map old states to merged states
        mapping = [
            coreMap[self.core(state)]
            for state in lr1
        ]
        self.go = [{} for _ in self.states]
        self.action = [{} for _ in self.states]
        # Build GOTO and SHIFT entries
        for from_state in range(len(tr)):
            for symbol, to_state in tr[from_state].items():
                a = mapping[from_state]
                b = mapping[to_state]
                if self.isNt(symbol):
                    self.go[a][symbol] = b
                else:
                    self.addAction(a, symbol, ("s", b))
        # Build REDUCE and ACCEPT entries
        for i, state in enumerate(self.states):
            for p, dot, look in state:
                lhs, rhs = self.pr[p]
                if dot == len(rhs):
                    if p == 0:
                        self.addAction(i, look, ("a", 0))
                    else:
                        self.addAction(i, look, ("r", p))
    # Parse input
    def parse(self, input_tokens):
        symbols = input_tokens + [END]
        stackState = [0]
        pos = 0
        while pos < len(symbols):
            state = stackState[-1]
            look = symbols[pos]
            if look not in self.action[state]:
                print(
                    'Syntax error: unexpected "' + look
                    + '" in state ' + str(state)
                )
                return False
            action_type, value = self.action[state][look]
            # SHIFT
            if action_type == "s":
                stackState.append(value)
                pos += 1
            # REDUCE
            elif action_type == "r":
                lhs, rhs = self.pr[value]
                for _ in range(len(rhs)):
                    stackState.pop()
                next_state = self.go[stackState[-1]][lhs]
                stackState.append(next_state)
            # ACCEPT
            else:
                print("Accepted.")
                return True
        return False
    # Print merged LALR states
    def printStates(self):
        print("Merged LALR states:")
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
parser = Lalr()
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
