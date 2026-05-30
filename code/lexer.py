import ply.lex as lex
import re

# The following keywords were defined in FORTRAN 77: assign, backspace, block data, call, close, common, continue, data, dimension, 
# do, else, else if, end, endfile, endif, entry, equivalence, external, format, function, goto, if, implicit, inquire, intrinsic,
# open, parameter, pause, print, program, read, return, rewind, rewrite, save, stop, subroutine, then, write.

reserved = { #perguntar ao stor
    'program': 'PROGRAM',
    'integer': 'INTEGER',
    'real': 'REAL',
    'double': 'DOUBLE', #X
    'logical': 'LOGICAL',
    'mod': 'MOD',
    'precision': 'PRECISION', #X
    'if': 'IF',
    'then': 'THEN',
    'else': 'ELSE',
    'endif': 'ENDIF',
    'do': 'DO',
    'goto': 'GOTO',
    'continue': 'CONTINUE',
    'stop': 'STOP',
    'end': 'END',
    'print': 'PRINT',
    'read': 'READ',
    'write': 'WRITE', #X
    'function': 'FUNCTION',
    'subroutine': 'SUBROUTINE',
    'return': 'RETURN',
}

# list of (non-literal) token names
tokens = ('LABEL', 'IDEN', 'STRING', 'INT', 'FLOAT', 'PLUS', 'MINUS', 'ASTERISK', 'DIVIDE', 
          'EQ', 'NE', 'LT', 'LE', 'GT', 'GE', 'AND', 'OR', 'NOT', 'TRUE', 'FALSE') + tuple(reserved.values())

# literal tokens, single symbol, name same as lexeme
literals = ('(', ')', ',', ':', '=')

# literal-defined tokens follow longest regex first
t_PLUS     = r'\+'
t_MINUS    = r'-'
t_ASTERISK = r'\*'
t_DIVIDE   = r'/'

t_EQ       = r'\.EQ\.'
t_NE       = r'\.NE\.'
t_LT       = r'\.LT\.'
t_LE       = r'\.LE\.'
t_GT       = r'\.GT\.'
t_GE       = r'\.GE\.'
t_AND      = r'\.AND\.'
t_OR       = r'\.OR\.'
t_NOT      = r'\.NOT\.'
t_TRUE     = r'\.TRUE\.'
t_FALSE    = r'\.FALSE\.'

# function-defined tokens follow definition order

def t_IDEN(t):
   r'[a-z][a-z0-9]*'
   t.type = reserved.get(t.value.lower(), 'IDEN')
   return t

def t_STRING(t):
   r"'(?:[^']|'')*'"
   t.value = t.value[1:-1].replace("''", "'")
   return t

def t_LABEL(t):
  r'^\d+'
  t.value = int(t.value)
  return t

def t_FLOAT(t):
  r'\d+\.\d*|\.\d+'
  t.value = float(t.value)
  return t

def t_INT(t):
  r'\d+'
  t.value = int(t.value)
  return t
   

# set of symbols to ignore
t_ignore = ' \t'

# new line handler
def t_newline(t):
    r'\n'
    t.lexer.lineno += 1

# error handler
def t_error(t):
  print(f"Illegal character: {t.value[0]} na linha {t.lexer.lineno}")
  t.lexer.skip(1)

lexer = lex.lex(reflags=re.MULTILINE | re.IGNORECASE) # multiline -> ^ funciona para todas as linhas