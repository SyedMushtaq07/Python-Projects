import re
import math
from collections import deque

class ExpressionEvaluator:
    def __init__(self):
        self.variables = {}
        self.functions = {
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'sqrt': math.sqrt,
            'abs': abs,
            'log': math.log10,
            'ln': math.log,
            'exp': math.exp,
            'floor': math.floor,
            'ceil': math.ceil,
            'round': round,
            'pow': pow,
            'min': min,
            'max': max
        }
        self.constants = {
            'pi': math.pi,
            'e': math.e,
            'tau': math.tau
        }
    
    def tokenize(self, expression):
        """Convert expression to tokens"""
        expression = expression.replace(' ', '')
        tokens = []
        i = 0
        
        while i < len(expression):
            # Numbers (including decimals)
            if expression[i].isdigit() or expression[i] == '.':
                num = ''
                while i < len(expression) and (expression[i].isdigit() or expression[i] == '.'):
                    num += expression[i]
                    i += 1
                tokens.append(('NUMBER', float(num)))
            
            # Variables and functions
            elif expression[i].isalpha():
                name = ''
                while i < len(expression) and (expression[i].isalnum() or expression[i] == '_'):
                    name += expression[i]
                    i += 1
                
                if name in self.functions:
                    tokens.append(('FUNCTION', name))
                elif name in self.constants:
                    tokens.append(('NUMBER', self.constants[name]))
                else:
                    tokens.append(('VARIABLE', name))
            
            # Operators and parentheses
            elif expression[i] in '+-*/^%()':
                tokens.append(('OPERATOR', expression[i]))
                i += 1
            
            # Comma for function arguments
            elif expression[i] == ',':
                tokens.append(('COMMA', ','))
                i += 1
            
            else:
                raise ValueError(f"Invalid character: {expression[i]}")
        
        return tokens
    
    def get_precedence(self, op):
        """Get operator precedence"""
        precedence = {'+': 1, '-': 1, '*': 2, '/': 2, '%': 2, '^': 3}
        return precedence.get(op, 0)
    
    def is_right_associative(self, op):
        """Check if operator is right associative"""
        return op == '^'
    
    def infix_to_postfix(self, tokens):
        """Convert infix notation to postfix (RPN)"""
        output = []
        stack = []
        
        for token_type, value in tokens:
            if token_type == 'NUMBER':
                output.append(('NUMBER', value))
            
            elif token_type == 'VARIABLE':
                output.append(('VARIABLE', value))
            
            elif token_type == 'FUNCTION':
                stack.append(('FUNCTION', value))
            
            elif token_type == 'COMMA':
                while stack and stack[-1][1] != '(':
                    output.append(stack.pop())
            
            elif token_type == 'OPERATOR':
                if value == '(':
                    stack.append(('OPERATOR', value))
                
                elif value == ')':
                    while stack and stack[-1][1] != '(':
                        output.append(stack.pop())
                    
                    if stack:
                        stack.pop()  # Remove '('
                    
                    if stack and stack[-1][0] == 'FUNCTION':
                        output.append(stack.pop())
                
                else:
                    while (stack and stack[-1][0] == 'OPERATOR' and 
                           stack[-1][1] != '(' and
                           (self.get_precedence(stack[-1][1]) > self.get_precedence(value) or
                            (self.get_precedence(stack[-1][1]) == self.get_precedence(value) and
                             not self.is_right_associative(value)))):
                        output.append(stack.pop())
                    
                    stack.append(('OPERATOR', value))
        
        while stack:
            output.append(stack.pop())
        
        return output
    
    def evaluate_postfix(self, postfix):
        """Evaluate postfix expression"""
        stack = []
        
        for token_type, value in postfix:
            if token_type == 'NUMBER':
                stack.append(value)
            
            elif token_type == 'VARIABLE':
                if value in self.variables:
                    stack.append(self.variables[value])
                else:
                    raise ValueError(f"Undefined variable: {value}")
            
            elif token_type == 'OPERATOR':
                if len(stack) < 2:
                    raise ValueError("Invalid expression")
                
                b = stack.pop()
                a = stack.pop()
                
                if value == '+':
                    stack.append(a + b)
                elif value == '-':
                    stack.append(a - b)
                elif value == '*':
                    stack.append(a * b)
                elif value == '/':
                    if b == 0:
                        raise ValueError("Division by zero")
                    stack.append(a / b)
                elif value == '^':
                    stack.append(a ** b)
                elif value == '%':
                    stack.append(a % b)
            
            elif token_type == 'FUNCTION':
                func = self.functions[value]
                
                # Determine number of arguments
                if value in ['pow', 'min', 'max']:
                    if len(stack) < 2:
                        raise ValueError(f"Function {value} requires 2 arguments")
                    b = stack.pop()
                    a = stack.pop()
                    stack.append(func(a, b))
                else:
                    if len(stack) < 1:
                        raise ValueError(f"Function {value} requires 1 argument")
                    a = stack.pop()
                    stack.append(func(a))
        
        if len(stack) != 1:
            raise ValueError("Invalid expression")
        
        return stack[0]
    
    def evaluate(self, expression):
        """Evaluate an expression"""
        tokens = self.tokenize(expression)
        postfix = self.infix_to_postfix(tokens)
        result = self.evaluate_postfix(postfix)
        return result
    
    def set_variable(self, name, value):
        """Set a variable value"""
        self.variables[name] = value
    
    def get_variable(self, name):
        """Get a variable value"""
        return self.variables.get(name)
    
    def clear_variables(self):
        """Clear all variables"""
        self.variables = {}
    
    def list_variables(self):
        """List all variables"""
        return dict(self.variables)
    
    def list_functions(self):
        """List all available functions"""
        return list(self.functions.keys())
    
    def list_constants(self):
        """List all constants"""
        return dict(self.constants)

def demo():
    print("="*60)
    print("EXPRESSION EVALUATOR DEMO")
    print("="*60 + "\n")
    
    evaluator = ExpressionEvaluator()
    
    print("1. Basic Arithmetic:")
    print("-" * 60)
    expressions = [
        "2 + 3 * 4",
        "10 - 2 * 3",
        "(2 + 3) * 4",
        "100 / 4 / 5",
        "2 ^ 3 ^ 2"
    ]
    for expr in expressions:
        result = evaluator.evaluate(expr)
        print(f"  {expr} = {result}")
    print()
    
    print("2. Functions:")
    print("-" * 60)
    expressions = [
        "sqrt(16)",
        "sin(pi/2)",
        "cos(0)",
        "abs(-5)",
        "pow(2, 8)",
        "max(10, 20)"
    ]
    for expr in expressions:
        result = evaluator.evaluate(expr)
        print(f"  {expr} = {result:.4f}")
    print()
    
    print("3. Variables:")
    print("-" * 60)
    evaluator.set_variable('x', 10)
    evaluator.set_variable('y', 5)
    print(f"  x = {evaluator.get_variable('x')}")
    print(f"  y = {evaluator.get_variable('y')}")
    
    expressions = [
        "x + y",
        "x * y",
        "x ^ 2 + y ^ 2",
        "sqrt(x^2 + y^2)"
    ]
    for expr in expressions:
        result = evaluator.evaluate(expr)
        print(f"  {expr} = {result:.4f}")
    print()
    
    print("4. Complex Expressions:")
    print("-" * 60)
    expressions = [
        "2 * sin(pi/4) + cos(pi/3)",
        "(3 + 4) * (5 - 2) / 7",
        "sqrt(pow(3, 2) + pow(4, 2))",
        "log(100) + ln(e)"
    ]
    for expr in expressions:
        result = evaluator.evaluate(expr)
        print(f"  {expr} = {result:.4f}")
    print()
    
    print("5. Constants:")
    print("-" * 60)
    constants = evaluator.list_constants()
    for name, value in constants.items():
        print(f"  {name} = {value:.6f}")
    
    print("\n" + "="*60)

def interactive():
    print("\n" + "="*60)
    print("INTERACTIVE EXPRESSION EVALUATOR")
    print("="*60)
    print("\nCommands:")
    print("  eval <expression>     - Evaluate expression")
    print("  set <var> <value>     - Set variable")
    print("  get <var>             - Get variable value")
    print("  vars                  - List all variables")
    print("  clear                 - Clear all variables")
    print("  functions             - List available functions")
    print("  constants             - List available constants")
    print("  help                  - Show help")
    print("  demo                  - Run demo")
    print("  exit                  - Quit")
    print("\nOperators: + - * / ^ % ( )")
    print("You can also directly type expressions to evaluate")
    print("\n" + "="*60 + "\n")
    
    evaluator = ExpressionEvaluator()
    
    while True:
        try:
            user_input = input(">>> ").strip()
            if not user_input:
                continue
            
            parts = user_input.split(None, 1)
            cmd = parts[0]
            args = parts[1] if len(parts) > 1 else ""
            
            if cmd == "exit":
                break
            
            elif cmd == "eval" and args:
                result = evaluator.evaluate(args)
                print(f"Result: {result}")
            
            elif cmd == "set" and args:
                var_parts = args.split(None, 1)
                if len(var_parts) == 2:
                    var_name = var_parts[0]
                    var_value = evaluator.evaluate(var_parts[1])
                    evaluator.set_variable(var_name, var_value)
                    print(f"✓ {var_name} = {var_value}")
                else:
                    print("Usage: set <var> <value>")
            
            elif cmd == "get" and args:
                value = evaluator.get_variable(args)
                if value is not None:
                    print(f"{args} = {value}")
                else:
                    print(f"Variable '{args}' not defined")
            
            elif cmd == "vars":
                variables = evaluator.list_variables()
                if variables:
                    print("\nVariables:")
                    for name, value in variables.items():
                        print(f"  {name} = {value}")
                else:
                    print("No variables defined")
            
            elif cmd == "clear":
                evaluator.clear_variables()
                print("✓ Cleared all variables")
            
            elif cmd == "functions":
                functions = evaluator.list_functions()
                print("\nAvailable Functions:")
                for func in sorted(functions):
                    print(f"  {func}")
            
            elif cmd == "constants":
                constants = evaluator.list_constants()
                print("\nAvailable Constants:")
                for name, value in constants.items():
                    print(f"  {name} = {value:.6f}")
            
            elif cmd == "help":
                print("\nOperators:")
                print("  +  Addition")
                print("  -  Subtraction")
                print("  *  Multiplication")
                print("  /  Division")
                print("  ^  Exponentiation")
                print("  %  Modulo")
                print("\nExamples:")
                print("  2 + 3 * 4")
                print("  sqrt(16)")
                print("  sin(pi/2)")
                print("  set x 10")
                print("  x^2 + 5")
            
            elif cmd == "demo":
                demo()
            
            else:
                # Try to evaluate as expression
                try:
                    result = evaluator.evaluate(user_input)
                    print(f"Result: {result}")
                except:
                    print("Invalid command or expression")
        
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nGoodbye!")

if __name__ == "__main__":
    print("\nExpression Evaluator")
    print("1. Demo")
    print("2. Interactive")
    print("3. Exit")
    
    while True:
        try:
            choice = input("\nChoice (1-3): ").strip()
            
            if choice == "1":
                demo()
            elif choice == "2":
                interactive()
            elif choice == "3":
                print("\nGoodbye!")
                break
            else:
                print("Invalid choice")
        
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
