       IDENTIFICATION DIVISION.
       PROGRAM-ID. DARLAUSK.
       REMARKS. AUSKUNFT ZU EINEM DARLEHEN: RESTSCHULD, RATE, WOHER SIE
                KOMMT UND WANN DAS DARLEHEN ZURUECKGEZAHLT IST.
                ZUERST FUER VORFUEHRUNGEN UNTER CMS.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FRAGEN ASSIGN TO UT-S-FRAGEN.
       DATA DIVISION.
       FILE SECTION.
       FD  FRAGEN  LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS FSATZ.
       01  FSATZ.
           02  F-NUMMER        PICTURE X(8).
           02  FILLER          PICTURE X(72).
       WORKING-STORAGE SECTION.
       77  LEER                PICTURE X VALUE SPACE.
       77  WAS                 PICTURE X(8).
       77  ZUSTAND             PICTURE 9 VALUE 0.
       77  ANZAHL              PICTURE S9(5) COMPUTATIONAL-3.
       77  UEBRIG              PICTURE S9(9)V99 COMPUTATIONAL-3.
       77  MONATE              PICTURE S9(5) COMPUTATIONAL-3.
       77  JAHR                PICTURE S9(5) COMPUTATIONAL-3.
       77  A-S                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
       77  A-N                 PICTURE ZZ9.
       01  LETZTE.
           02  L-JJ            PICTURE 99.
           02  L-MM            PICTURE 99.
       01  SCHLUSSTAG.
           02  S-MM            PICTURE 99.
           02  FILLER          PICTURE XXX VALUE '.19'.
           02  S-JJ            PICTURE 99.
           COPY DARLKTO.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT FRAGEN.
       FRAGE.
           DISPLAY 'DARLEHENSNUMMER, ODER ENDE'.
           READ FRAGEN AT END GO TO SCHLUSS.
           IF F-NUMMER = 'ENDE' OR F-NUMMER = 'ende' GO TO SCHLUSS.
           MOVE 'AUF' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           MOVE 'LIES' TO WAS.
       SUCHEN.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           IF ZUSTAND = 1
               DISPLAY 'DIESES DARLEHEN GIBT ES NICHT'
               GO TO ZU.
           IF D-NUMMER NOT = F-NUMMER GO TO SUCHEN.
           DISPLAY LEER.
           IF D-ART = 'P'
               DISPLAY 'PRIVATDARLEHEN  ' D-NUMMER ' ' D-NAME.
           IF D-ART = 'B'
               DISPLAY 'FIRMENKREDIT    ' D-NUMMER ' ' D-NAME.
           IF D-ART = 'M'
               DISPLAY 'HYPOTHEK        ' D-NUMMER ' ' D-NAME.
           MOVE D-URSPRUNG TO A-S.
           DISPLAY 'AUSGEZAHLT          ' A-S.
           MOVE D-GEZAHLT TO A-S.
           DISPLAY 'RATE DIESES MONATS  ' A-S.
           MOVE D-REST TO A-S.
           DISPLAY 'RESTSCHULD          ' A-S.
           IF D-GIRO = SPACES
               DISPLAY 'DIE RATE WIRD AM SCHALTER GEZAHLT'
           ELSE
               DISPLAY 'DIE RATE KOMMT VOM GIROKONTO ' D-GIRO.
           IF D-REST = ZERO OR D-RATE = ZERO
               DISPLAY 'GANZ ZURUECKGEZAHLT'
               GO TO ZU.
           DIVIDE D-RATE INTO D-REST GIVING ANZAHL.
           COMPUTE UEBRIG = D-REST - ANZAHL * D-RATE.
           IF UEBRIG GREATER ZERO ADD 1 TO ANZAHL.
           MOVE D-LETZTE TO LETZTE.
           COMPUTE MONATE = L-JJ * 12 + L-MM - 1 + ANZAHL.
           DIVIDE 12 INTO MONATE GIVING JAHR.
           COMPUTE S-MM = MONATE - JAHR * 12 + 1.
           MOVE JAHR TO S-JJ.
           MOVE ANZAHL TO A-N.
           IF JAHR GREATER 99
               DISPLAY 'NOCH ' A-N ' RATEN, NACH DEM JAHR 1999'
           ELSE
               DISPLAY 'NOCH ' A-N ' RATEN, LETZTE IM ' SCHLUSSTAG.
       ZU.
           MOVE 'ZU' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           DISPLAY LEER.
           GO TO FRAGE.
       SCHLUSS.
           CLOSE FRAGEN.
           STOP RUN.
