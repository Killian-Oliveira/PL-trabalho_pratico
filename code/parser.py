import ply.yacc as yacc

from lexer import tokens


def p_program(p):
    '''program : PROGRAM IDEN instruction_block END'''

    p[0] = ('PROGRAM', p[2], p[3], 'END')

def p_instruction_block(p):
    '''instruction_block : instruction_block instruction
                    | instruction'''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]

def p_instruction(p):
    '''instruction : LABEL command
                   | command'''
    if len(p) == 3:
        p[0] = ('LABEL', p[1], p[2])
    else:
        p[0] = p[1]

def p_command(p):
    '''command : declaration
               | atribution
               | io
               | control
               | CONTINUE
               | STOP'''

    p[0] = p[1]




def p_declaration(p):
    '''declaration : type id_list'''

    p[0] = ('DECLARATION', p[1], p[2])

def p_type(p):
    '''type : INTEGER
            | REAL
            | LOGICAL'''
    
    p[0] = p[1]

def p_id_list(p):
    '''id_list : id_list ',' declare_id
               | declare_id'''
    
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_declare_id(p):
    '''declare_id : IDEN
                  | IDEN '(' INT ')' '''
    
    if len(p) == 5:
        p[0] = ('ARRAY_DECL', p[1], p[3])
    else:
        p[0] = p[1]



def p_atribution(p):
    '''atribution : IDEN '=' expression
                  | IDEN '(' expression ')' '=' expression'''
    
    if len(p) == 7:
        p[0] = ('ASSIGN_ARRAY', ('IDEN', p[1]), p[3], p[6])
    else:
        p[0] = ('ASSIGN', ('IDEN', p[1]), p[3])



def p_io(p):
    '''io : PRINT ASTERISK ',' print_list
          | READ ASTERISK ',' read_list'''
    
    if p.slice[1].type == 'PRINT':
        p[0] = ('PRINT', p[4])
    else:
        p[0] = ('READ', p[4])
    
def p_print_list(p):
    '''print_list : print_list ',' print_element
                  | print_element'''
    
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_print_element(p):
    '''print_element : expression
                     | STRING'''
    if p.slice[1].type == 'STRING':
        p[0] = ('STRING', p[1])
    else:
        p[0] = p[1]

def p_read_list(p):
    '''read_list : read_list ',' read_element
                 | read_element'''
    
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_read_element(p):
    '''read_element : IDEN
                    | IDEN '(' expression ')' '''
    
    if len(p) == 5:
        p[0] = ('ARRAY_ACCESS', ('IDEN', p[1]), p[3])
    else:
        p[0] = ('IDEN', p[1])



def p_control(p):
    '''control : GOTO INT
               | DO INT IDEN '=' expression ',' expression
               | IF '(' expression ')' THEN instruction_block ENDIF
               | IF '(' expression ')' THEN instruction_block ELSE instruction_block ENDIF'''
    
    if len(p) == 10:
        p[0] = ('IF_ELSE', p[3], p[6], p[8])
    elif len(p) == 8 and p.slice[1].type == 'IF':
        p[0] = ('IF', p[3], p[6])
    elif len(p) == 8:
        p[0] = ('DO', p[2], ('IDEN', p[3]), p[5], p[7])
    else:
        p[0] = ('GOTO', p[2])

def p_expression_list(p):
    '''expression_list : expression_list ',' expression
               | expression'''
    
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]
    
def p_expression(p): #apenas para ser mais legivel
    '''expression : expression_or'''

    p[0] = p[1]

def p_expression_or(p):
    '''expression_or : expression_or OR expression_and
                     | expression_and'''
    
    if len(p) == 4:
        p[0] = ('OR', p[1], p[3])
    else:
        p[0] = p[1]

def p_expression_and(p):
    '''expression_and : expression_and AND expression_not
                      | expression_not'''
    
    if len(p) == 4:
        p[0] = ('AND', p[1], p[3])
    else:
        p[0] = p[1]

def p_expression_not(p):
    '''expression_not : NOT expression_not
                     | expression_relational'''
    
    if len(p) == 3:
        p[0] = ('NOT', p[2])
    else:
        p[0] = p[1]
    
def p_expression_relational(p):
    '''expression_relational : expression_aritmetic operator_rel expression_aritmetic
                             | expression_aritmetic
                             | TRUE
                             | FALSE'''
    
    if len(p) == 4:
        p[0] = (p[2], p[1], p[3])
    elif p.slice[1].type in ['TRUE', 'FALSE']:
        p[0] = ('LOGICAL', p[1])
    else:
        p[0] = p[1]

def p_operator_rel(p):
    '''operator_rel : EQ
                    | NE
                    | LT
                    | LE
                    | GT
                    | GE'''
    
    p[0] = p.slice[1].type

def p_expression_aritmetic(p):
    '''expression_aritmetic : expression_aritmetic PLUS term
                            | expression_aritmetic MINUS term
                            | term'''
    
    if len(p) == 4:
        p[0] = (p.slice[2].type, p[1], p[3])
    else:
        p[0] = p[1]

def p_term(p):
    '''term : term ASTERISK factor
            | term DIVIDE factor
            | factor'''
    
    if len(p) == 4:
        p[0] = (p.slice[2].type, p[1], p[3])
    else:
        p[0]=p[1]

def p_factor(p):
    '''factor : MINUS factor
              | '(' expression ')'
              | MOD '(' expression ',' expression ')'
              | IDEN
              | IDEN '(' expression_list ')'
              | INT
              | FLOAT'''
    
    if len(p) == 3:
        p[0] = ('UNARY_MINUS', p[2])
    elif len(p) == 4:
        p[0] = p[2]
    elif len(p) == 7:
        p[0] = ('MOD', p[3], p[5])
    elif len(p) == 5:
        p[0] = ('CALL_OR_ARRAY', ('IDEN', p[1]), p[3])
    else:
        tipo_token = p.slice[1].type
        p[0] = (tipo_token, p[1])



def p_error(p):
    if p:
        print(f"Erro Sintático: Token inesperado '{p.value}' (tipo {p.type}) na linha {p.lineno}")
    else:
        print("Erro Sintático: Fim de ficheiro inesperado. Falta um END?")

parser = yacc.yacc()