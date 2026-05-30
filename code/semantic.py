class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {} #tabela de simbolos
        self.errors = 0
        self.defined_labels = set()
        self.requested_labels = set()

    def analyze(self, ast):
        print("--- A iniciar Análise Semântica ---")
        self.visit(ast)
        
        #verificar se as labels correspondem
        missing_labels = self.requested_labels - self.defined_labels
        for label in missing_labels:
             print(f"Erro Semântico: Label {label} foi invocada (GOTO ou DO) mas nunca foi definida.")
             self.errors += 1
        

        if self.errors == 0:
            print("Sucesso: Nenhum erro semântico encontrado!")
        else:
            print(f"Falha: Encontrados {self.errors} erros semânticos.")

    def visit(self, node):
        
        if isinstance(node, list):
            for child in node:
                self.visit(child)
            return

        if not isinstance(node, tuple):
            return

        node_type = node[0]

        method_name = f'visit_{node_type}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node): #caso não haja função especifica
        for child in node[1:]:
            self.visit(child)
    

    # --------------------------- FUNÇÕES ---------------------------

    # --- Variaveis ---

    def visit_INT(self, node):
        return 'INTEGER'

    def visit_FLOAT(self, node):
        return 'REAL'

    def visit_STRING(self, node):
        return 'STRING'

    def visit_LOGICAL(self, node):
        return 'LOGICAL'

    def visit_IDEN(self, node):
        _, var_name = node

        if var_name not in self.symbol_table:
            print(f"Erro Semântico: Variável '{var_name}' usada sem ser declarada!")
            self.errors += 1
            return None
        
        info = self.symbol_table[var_name]
        if info['is_array']:
            print(f"Erro Semântico: O array '{var_name}' está a ser usado sem índice.")
            self.errors += 1
            return None
        
        return info['type']
    
    # --- Operações aritmeticas ---

    def _check_aritmetic(self, node, op_name):
        _, esq, dir = node
        tipo_esq = self.visit(esq)
        tipo_dir = self.visit(dir)
        
        if not tipo_esq or not tipo_dir:
            return None
        
        if tipo_esq in ['LOGICAL', 'STRING'] or tipo_dir in ['LOGICAL', 'STRING']:
            print(f"Erro Semântico: Operador '{op_name}' não suporta tipos não-numéricos ({tipo_esq} e {tipo_dir}).")
            self.errors += 1
            return None
        
        # int + real = real; same + same = same
        if tipo_esq == 'REAL' or tipo_dir == 'REAL':
            return 'REAL'
        return 'INTEGER'


    def visit_PLUS(self, node):
        return self._check_aritmetic(node, 'PLUS')
    def visit_MINUS(self, node):
        return self._check_aritmetic(node, 'MINUS')
    def visit_ASTERISK(self, node):
        return self._check_aritmetic(node, 'ASTERISK')
    def visit_DIVIDE(self, node):
        return self._check_aritmetic(node, 'DIVIDE')
    
    def visit_MOD(self, node):
        _, arg1, arg2 = node
        t1 = self.visit(arg1)
        t2 = self.visit(arg2)
        
        if t1 != 'INTEGER' or t2 != 'INTEGER':
            print("Erro Semântico: A função MOD exige dois argumentos do tipo INTEGER.")
            self.errors += 1
        return 'INTEGER'
    
    def visit_UNARY_MINUS(self, node):
        _, expr = node
        tipo_expr = self.visit(expr)
        if tipo_expr not in ['INTEGER', 'REAL']:
            print("Erro Semântico: O operador unário '-' exige um valor numérico.")
            self.errors += 1
            return None
        return tipo_expr
    
    # --- Operações relacionais ---

    def _check_relational(self, node, op_name):
        _, esq, dir = node
        tipo_esq = self.visit(esq)
        tipo_dir = self.visit(dir)
        
        if not tipo_esq or not tipo_dir:
            return 'LOGICAL'
            
        if tipo_esq in ['LOGICAL', 'STRING'] or tipo_dir in ['LOGICAL', 'STRING']:
            print(f"Erro Semântico: Operador '{op_name}' só pode comparar tipos numéricos.")
            self.errors += 1
            
        return 'LOGICAL' #tem que dar sempre logical
    
    def visit_EQ(self, node):
        return self._check_relational(node, 'EQ')
    def visit_NE(self, node):
        return self._check_relational(node, 'NE')
    def visit_LT(self, node):
        return self._check_relational(node, 'LT')
    def visit_LE(self, node):
        return self._check_relational(node, 'LE')
    def visit_GT(self, node):
        return self._check_relational(node, 'GT')
    def visit_GE(self, node):
        return self._check_relational(node, 'GE')

    # --- Operações logicas ---

    def _check_logical_binary(self, node, op_name):
        _, esq, dir = node
        tipo_esq = self.visit(esq)
        tipo_dir = self.visit(dir)
        
        if tipo_esq != 'LOGICAL' or tipo_dir != 'LOGICAL':
            print(f"Erro Semântico: Operador '{op_name}' exige operandos do tipo LOGICAL.")
            self.errors += 1
        return 'LOGICAL'
    
    def visit_AND(self, node):
        return self._check_logical_binary(node, 'AND')
    def visit_OR(self, node):
        return self._check_logical_binary(node, 'OR')
    
    def visit_NOT(self, node):
        _, expr = node
        tipo_expr = self.visit(expr)
        if tipo_expr != 'LOGICAL':
            print("Erro Semântico: Operador 'NOT' exige um operando do tipo LOGICAL.")
            self.errors += 1
        return 'LOGICAL'

    # --- Decisoes (ifs, elses, etc.) ---

    def visit_IF(self, node):
        _, condicao, bloco_then = node
        tipo_cond = self.visit(condicao)
        
        if tipo_cond != 'LOGICAL':
            print("Erro Semântico: A condição do IF deve ser do tipo LOGICAL.")
            self.errors += 1
            
        self.visit(bloco_then) #verificar o bloco
    
    def visit_IF_ELSE(self, node):
        _, condicao, bloco_then, bloco_else = node
        tipo_cond = self.visit(condicao)
        
        if tipo_cond != 'LOGICAL':
            print("Erro Semântico: A condição do IF deve ser do tipo LOGICAL.")
            self.errors += 1
            
        self.visit(bloco_then) #verificar os blocos
        self.visit(bloco_else)

    # --- ciclos e Labels ---

    def visit_DO(self, node):
        # exemplo: node = ('DO', 10, ('IDEN', 'I'), ('INT', 1), ('IDEN', 'N'))
        _, label, iden_node, start_node, end_node = node
        label = int(label)

        self.requested_labels.add(label)
        
        tipo_var = self.visit(iden_node)
        tipo_start = self.visit(start_node)
        tipo_end = self.visit(end_node)
        
        if tipo_var != 'INTEGER' or tipo_start != 'INTEGER' or tipo_end != 'INTEGER':
            print("Erro Semântico: O ciclo DO exige que a variável de controlo e os seus limites sejam INTEGER.")
            self.errors += 1


    def visit_LABEL(self, node):
        # exemplo: node = ('LABEL', 10, ('CONTINUE',)) ou ('LABEL', 10, ('ASSIGN', ...))
        _, label_num, command = node
        label_num = int(label_num)
        
        if label_num in self.defined_labels:
            print(f"Erro Semântico: Label {label_num} declarada múltiplas vezes.")
            self.errors += 1
        else:
            self.defined_labels.add(label_num)
            
        self.visit(command)

    def visit_GOTO(self, node):
        #exemplo node = ('GOTO', 10)
        _, label_num = node
        label_num = int(label_num)
        
        self.requested_labels.add(label_num)


    # --- Atribuicoes a variaveis ---

    def visit_DECLARATION(self, node):
        _, var_type, var_list = node
        
        for item in var_list:
            # pode ser string 'N' ou tuplo ('ARRAY_DECL', 'A', 10)
            if isinstance(item, tuple) and item[0] == 'ARRAY_DECL':
                _, var_name, size = item
                if var_name in self.symbol_table:
                    print(f"Erro Semântico: Variável/Array '{var_name}' já foi declarada!")
                    self.errors += 1
                else:
                    self.symbol_table[var_name] = {'type': var_type, 'is_array': True, 'size': size} # guardar 
            else:
                var_name = item
                if var_name in self.symbol_table:
                    print(f"Erro Semântico: Variável '{var_name}' já foi declarada!")
                    self.errors += 1
                else:
                    self.symbol_table[var_name] = {'type': var_type, 'is_array': False}
    
    def visit_ASSIGN(self, node):
        # exemplo: node = ('ASSIGN', ('IDEN', 'FAT'), ('INT', 1))
        _, iden_node, expr_node = node
        
        tipo_var = self.visit(iden_node)
        
        tipo_expr = self.visit(expr_node)

        if tipo_var and tipo_expr:
            if tipo_var != tipo_expr:
                print(f"Erro Semântico: Tipos incompatíveis. Não podes atribuir {tipo_expr} a uma variável {tipo_var}.")
                self.errors += 1


    def visit_ARRAY_ACCESS(self, node):
        _, iden_node, index_expr = node
        _, var_name = iden_node
        
        # Validar índice (tem de ser inteiro)
        tipo_idx = self.visit(index_expr)
        if tipo_idx != 'INTEGER':
            print(f"Erro Semântico: O índice do array '{var_name}' deve ser um número inteiro.")
            self.errors += 1

        if var_name not in self.symbol_table:
            print(f"Erro Semântico: Array '{var_name}' não declarado.")
            self.errors += 1
            return None
            
        info = self.symbol_table[var_name]
        if not info['is_array']:
             print(f"Erro Semântico: Tentativa de indexar '{var_name}', mas não é um array.")
             self.errors += 1
             return None
             
        return info['type']
    
    def visit_ASSIGN_ARRAY(self, node):
        _, iden_node, index_expr, value_expr = node
        _, var_name = iden_node
        
        tipo_idx = self.visit(index_expr)
        if tipo_idx != 'INTEGER':
            print(f"Erro Semântico: O índice de '{var_name}' deve ser INTEGER.")
            self.errors += 1
            
        tipo_valor = self.visit(value_expr)
        
        if var_name not in self.symbol_table:
             print(f"Erro Semântico: Array '{var_name}' não declarado.")
             self.errors += 1
        else:
             info = self.symbol_table[var_name]
             if not info['is_array']:
                 print(f"Erro Semântico: '{var_name}' não é um array.")
                 self.errors += 1
             elif info['type'] != tipo_valor:
                 print(f"Erro Semântico: Tentativa de atribuir {tipo_valor} a um array {info['type']}.")
                 self.errors += 1
    
    def visit_CALL_OR_ARRAY(self, node):
        _, iden_node, index_list = node

        if len(index_list) > 1:
            print("Erro Semântico: O nosso compilador só suporta arrays unidimensionais.")
            self.errors += 1
            
        return self.visit_ARRAY_ACCESS(('ARRAY_ACCESS', iden_node, index_list[0]))
    
    # --- Input e Output ---

    def visit_PRINT(self, node):
        _, lista_elementos = node

        for elemento in lista_elementos:
            self.visit(elemento)

    def visit_READ(self, node):
        _, lista_variaveis = node

        for variavel in lista_variaveis:
            self.visit(variavel)