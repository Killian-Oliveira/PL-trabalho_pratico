       PROGRAM TRIANG
       INTEGER A, B, C
       LOGICAL VALIDO
       PRINT *, 'INTRODUZA OS 3 LADOS DO TRIANGULO:'
       READ *, A
       READ *, B
       READ *, C
       VALIDO = (A .GT. 0) .AND. (B .GT. 0) .AND. (C .GT. 0)
       IF (.NOT. VALIDO) THEN
       PRINT *, 'LADOS INVALIDOS. O PROGRAMA VAI PARAR.'
       GOTO 99
       ENDIF
       IF (A .EQ. B .AND. B .EQ. C) THEN
       PRINT *, 'E UM TRIANGULO EQUILATERO'
       ELSE
       IF (A .EQ. B .OR. A .EQ. C .OR. B .EQ. C) THEN
       PRINT *, 'E UM TRIANGULO ISOSCELES'
       ELSE
       PRINT *, 'E UM TRIANGULO ESCALENO'
       ENDIF
       ENDIF
   99  CONTINUE
       END