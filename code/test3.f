       PROGRAM COLLATZ
       INTEGER N, PASSOS
       PRINT *, 'INTRODUZA UM NUMERO INICIAL:'
       READ *, N
       PASSOS = 0
   10  IF (N .GT. 1) THEN
       PRINT *, 'VALOR ATUAL: ', N
       IF (MOD(N, 2) .EQ. 0) THEN
       N = N / 2
       ELSE
       N = (3 * N) + 1
       ENDIF
       PASSOS = PASSOS + 1
       GOTO 10
       ENDIF
       PRINT *, 'CHEGOU AO: ', 1
       PRINT *, 'TOTAL DE PASSOS DEMORADOS: ', PASSOS
       END