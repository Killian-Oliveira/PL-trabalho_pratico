def preprocess_fortran(filename):
    full_code = ""
    with open(filename, 'r') as f:
        for line in f:
            #comentario
            if line[0:1].lower() in ['c', '*']:
                full_code += "\n" # mudar linha para contagem
                continue
            
            line = line.rstrip('\n').ljust(72)
            label = line[0:5].replace(' ', '')
            continuation = line[5]
            
            content = line[6:72].rstrip()

            if continuation not in [' ', '0']: #continuação
                full_code += content
            else:
                prefix = "" if full_code.strip() == "" else "\n" #primeira linha

                full_code += f"{prefix}{label}{content}"
    
    return full_code