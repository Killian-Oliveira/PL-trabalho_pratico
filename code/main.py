from pre_processor import preprocess_fortran
from lexer import lexer
from parser import parser
from semantic import SemanticAnalyzer
from code_gen import CodeGenerator

def run_compiler(filename):
    full_code = preprocess_fortran(filename) #preprocessar

    ast = parser.parse(full_code, lexer=lexer)

    if not ast: return
    
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)

    if analyzer.errors > 0: return
    
    generator = CodeGenerator(analyzer.symbol_table)
    ewvm_code = generator.generate(ast)

    output_filename = filename.replace(".f", ".txt")
    with open(output_filename, "w") as f:
        f.write(ewvm_code)
    
    print(f"Codigo guardado em {output_filename}")


if __name__ == "__main__":
    run_compiler("codigo.f")
