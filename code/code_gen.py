class CodeGenerator:
    def __init__(self, symbol_table):
        self.symbol_table = symbol_table
        self.code = []
        self.var_addresses = {}
        self.next_addr = 0
        self.do_loops = {}
        self.label_counter = 0

    def get_new_label(self, prefix):
        self.label_counter += 1
        return f"{prefix}{self.label_counter}"

    def generate(self, ast):
        print("--- A iniciar Geração de Código EWVM ---")
        
        for var_name, info in self.symbol_table.items():
            self.var_addresses[var_name] = self.next_addr
            
            if isinstance(info, dict) and info.get('is_array'):
                size = info['size']
                self.code.append(f"pushi {size + 1}")
                self.code.append(f"allocn\t// Alocar array '{var_name}' no Heap")
            else:
                self.code.append(f"pushi 0\t// Alocar variavel simples '{var_name}'")
            
            self.next_addr += 1

        self.code.append("start")
        
        self.visit(ast) #percorre a arvore AST
        
        self.code.append("stop")
        
        return "\n".join(self.code)

    def visit(self, node):
        if isinstance(node, list):
            for child in node:
                self.visit(child)
            return
        if not isinstance(node, tuple):
            return

        method_name = f'visit_{node[0]}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node): #caso não pertenca a função especifica
        for child in node[1:]:
            self.visit(child)

    # --------------------------- FUNÇÕES ---------------------------

    # --- Variaveis ---

    def visit_INT(self, node):
        self.code.append(f"pushi {node[1]}")

    def visit_FLOAT(self, node):
        self.code.append(f"pushf {node[1]}")

    def visit_STRING(self, node):
        self.code.append(f'pushs "{node[1]}"')

    def visit_IDEN(self, node):
        var_name = node[1]
        addr = self.var_addresses[var_name]
        self.code.append(f"pushg {addr}")

    # --- Operadores Relacionais ---

    def visit_EQ(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("equal")
    def visit_NE(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("equal")
        self.code.append("not")
    def visit_LT(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("inf")
    def visit_LE(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("infeq")
    def visit_GT(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("sup")
    def visit_GE(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("supeq")
    
    # --- Operadores Lógicos e Booleanos ---

    def visit_AND(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("and")
    def visit_OR(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("or")
    def visit_NOT(self, node):
        self.visit(node[1])
        self.code.append("not")
    def visit_LOGICAL(self, node):
        texto = node[1].replace('.', '').upper() #fix

        val = 1 if texto == 'TRUE' else 0
        self.code.append(f"pushi {val}")

    # --- Atribuicoes ---

    def visit_ASSIGN(self, node):
        _, iden_node, expr_node = node
        var_name = iden_node[1]
        addr = self.var_addresses[var_name]
        
        self.visit(expr_node)
        
        self.code.append(f"storeg {addr}")

    # --- Arrays ---

    def visit_ARRAY_ACCESS(self, node):
        _, iden_node, index_expr = node
        var_name = iden_node[1]
        addr = self.var_addresses[var_name]
        
        self.code.append(f"pushg {addr}\t// busca o endereco base '{var_name}'")
        self.visit(index_expr)
        self.code.append("loadn")
        
    def visit_ASSIGN_ARRAY(self, node):
        _, iden_node, index_expr, value_expr = node
        var_name = iden_node[1]
        addr = self.var_addresses[var_name]
        
        self.code.append(f"pushg {addr}\t// busca o endereco base'{var_name}'")
        self.visit(index_expr)
        self.visit(value_expr)
        self.code.append("storen")

    # --- Input e Output ---

    def visit_PRINT(self, node):
        _, elements = node
        for elem in elements:
            self.visit(elem)
            
            if elem[0] == 'STRING':
                self.code.append("writes")
            else:
                tipo = 'INTEGER' # default
                
                if elem[0] == 'IDEN':
                    tipo = self.symbol_table[elem[1]]['type']
                elif elem[0] == 'ARRAY_ACCESS':
                    nome_array = elem[1][1]
                    tipo = self.symbol_table[nome_array]['type']
                    
                if tipo == 'REAL':
                    self.code.append("writef")
                else:
                    self.code.append("writei")
        
        self.code.append("writeln")

    def visit_READ(self, node):
        _, variables = node
        for var_node in variables:
            if var_node[0] == 'IDEN':
                var_name = var_node[1]
                addr = self.var_addresses[var_name]
                var_type = self.symbol_table[var_name]['type']
                
                self.code.append("read")
                if var_type == 'INTEGER':
                    self.code.append("atoi")
                elif var_type == 'REAL':
                    self.code.append("atof")
                    
                self.code.append(f"storeg {addr}")
                
            elif var_node[0] == 'ARRAY_ACCESS':
                iden_node = var_node[1]
                index_expr = var_node[2]
                var_name = iden_node[1]
                
                addr = self.var_addresses[var_name]
                var_type = self.symbol_table[var_name]['type']
            
                self.code.append(f"pushg {addr}\t// Array '{var_name}'")
                self.visit(index_expr) 
                
                self.code.append("read")
                if var_type == 'INTEGER':
                    self.code.append("atoi")
                elif var_type == 'REAL':
                    self.code.append("atof")
                
                self.code.append("storen")
    
    def visit_CALL_OR_ARRAY(self, node):
        _, iden_node, index_list = node
        var_name = iden_node[1]
        addr = self.var_addresses[var_name]
        
        self.code.append(f"pushg {addr}\t// busca o endereco base do array '{var_name}'")
        self.visit(index_list[0])
        self.code.append("loadn")

    # --- Operações ---

    def visit_PLUS(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("add")

    def visit_MINUS(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("sub")

    def visit_ASTERISK(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("mul")

    def visit_DIVIDE(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("div")

    def visit_MOD(self, node):
        self.visit(node[1])
        self.visit(node[2])
        self.code.append("mod")

    def visit_UNARY_MINUS(self, node):
        # -X é igual a 0 - X
        self.code.append("pushi 0")
        self.visit(node[1])
        self.code.append("sub")

    # --- ciclos e ifs---

    def visit_DO(self, node):
        _, label_num, iden_node, start_node, end_node = node
        label_num = int(label_num)

        var_name = iden_node[1]
        addr = self.var_addresses[var_name]
        
        lbl_start = f"DO{label_num}START"
        lbl_end = f"DO{label_num}END"
        
        self.do_loops[label_num] = {'addr': addr, 'start': lbl_start, 'end': lbl_end}
        
        self.visit(start_node)
        self.code.append(f"storeg {addr}")
        
        self.code.append(f"{lbl_start}:") #inicio ciclo
        
        #verificar se ciclo acabou
        self.code.append(f"pushg {addr}")
        self.visit(end_node)
        self.code.append("infeq")
        self.code.append(f"jz {lbl_end}") #fim ciclo

    def visit_IF(self, node):
        _, cond_node, then_block = node
        label_end = self.get_new_label("ENDIF")
        
        self.visit(cond_node)
        self.code.append(f"jz {label_end}")
        
        self.visit(then_block)
        self.code.append(f"{label_end}:")

    def visit_IF_ELSE(self, node):
        _, cond_node, then_block, else_block = node
        label_else = self.get_new_label("ELSE")
        label_end = self.get_new_label("ENDIF")
        
        self.visit(cond_node)
        self.code.append(f"jz {label_else}")
        
        self.visit(then_block)
        self.code.append(f"jump {label_end}")
        
        self.code.append(f"{label_else}:")
        self.visit(else_block)
        self.code.append(f"{label_end}:")
        
    def visit_GOTO(self, node):
        _, label_num = node
        label_num = int(label_num)

        self.code.append(f"jump LABEL{label_num}")


    def visit_LABEL(self, node):
        _, label_num, command = node
        label_num = int(label_num)

        if label_num not in self.do_loops:
            self.code.append(f"LABEL{label_num}:")
        
        self.visit(command)
        

        if label_num in self.do_loops:
            loop_info = self.do_loops[label_num]
            addr = loop_info['addr']
            
            self.code.append(f"pushg {addr}")
            self.code.append("pushi 1")
            self.code.append("add")
            self.code.append(f"storeg {addr}")
            
            self.code.append(f"jump {loop_info['start']}")
            self.code.append(f"{loop_info['end']}:")