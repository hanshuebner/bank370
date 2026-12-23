       IDENTIFICATION DIVISION.
       PROGRAM-ID. DARLNEU.
       REMARKS. NEUE DARLEHEN IN DEN STAMM. KARTEN UND STAMM NACH
                NUMMER SORTIERT. DIE UMSTELLUNG IST DERSELBE LAUF MIT
                EINEM LEEREN STAMM. RESTSCHULD NULL AUF DER KARTE:
                NUR DAS GIROKONTO AENDERT SICH. GANZ ZURUECK-
                GEZAHLTE DARLEHEN FALLEN AUS DEM STAMM.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT KARTEN ASSIGN TO UT-S-KARTEN.
       DATA DIVISION.
       FILE SECTION.
       FD  KARTEN  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS KARTE-EIN.
       01  KARTE-EIN           PICTURE X(80).
       WORKING-STORAGE SECTION.
       77  WAS                 PICTURE X(8).
       77  ZUSTAND             PICTURE 9 VALUE 0.
       77  VORIGE              PICTURE X(8) VALUE LOW-VALUES.
       77  N-ALT               PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-NEU               PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-AENDER            PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-WEG               PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-FALSCH            PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  SUMME               PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  A-N                 PICTURE Z(6)9.
       77  A-S                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
       01  ALTER-SATZ          PICTURE X(120).
       01  KARTE.
           02  C-NUMMER        PICTURE X(8).
           02  C-STELLE        PICTURE 99.
           02  C-ART           PICTURE X.
           02  C-URSPRUNG      PICTURE 9(9)V99.
           02  C-REST          PICTURE 9(9)V99.
           02  C-RATE          PICTURE 9(7)V99.
           02  C-GIRO          PICTURE X(8).
           02  C-ERSTE         PICTURE X(4).
           02  C-NAME          PICTURE X(26).
           COPY DARLKTO.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT KARTEN.
           MOVE 'AUF' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           PERFORM STAMM-LESEN.
           PERFORM KARTE-LESEN.
       MISCHEN.
           MOVE ALTER-SATZ TO KONTO.
           IF D-NUMMER = HIGH-VALUES AND C-NUMMER = HIGH-VALUES
               GO TO SCHLUSS.
           IF C-NUMMER = D-NUMMER AND C-REST = ZERO
               MOVE C-GIRO TO D-GIRO
               MOVE KONTO TO ALTER-SATZ
               ADD 1 TO N-AENDER
               PERFORM KARTE-LESEN
               GO TO MISCHEN.
           IF C-NUMMER = D-NUMMER
               ADD 1 TO N-FALSCH
               DISPLAY '*** SCHON IM STAMM ' C-NUMMER
               PERFORM KARTE-LESEN
               GO TO MISCHEN.
           IF D-NUMMER LESS C-NUMMER
               PERFORM SCHREIBEN
               PERFORM STAMM-LESEN
               GO TO MISCHEN.
           IF C-REST = ZERO
               ADD 1 TO N-FALSCH
               DISPLAY '*** NICHT IM STAMM ' C-NUMMER
               PERFORM KARTE-LESEN
               GO TO MISCHEN.
           MOVE SPACES TO KONTO.
           MOVE C-NUMMER TO D-NUMMER.
           MOVE C-STELLE TO D-STELLE.
           MOVE C-ART TO D-ART.
           MOVE 'O' TO D-STATUS.
           MOVE C-NAME TO D-NAME.
           MOVE C-URSPRUNG TO D-URSPRUNG.
           MOVE C-REST TO D-REST.
           MOVE C-RATE TO D-RATE.
           MOVE ZERO TO D-GEZAHLT D-RATEN.
           MOVE C-GIRO TO D-GIRO.
           MOVE C-ERSTE TO D-ERSTE.
           MOVE '0000' TO D-LETZTE.
           ADD 1 TO N-NEU.
           PERFORM SCHREIBEN.
           PERFORM KARTE-LESEN.
           GO TO MISCHEN.
       SCHREIBEN.
           ADD D-REST TO SUMME.
           MOVE 'SCHREIB' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
       STAMM-LESEN.
           MOVE 'LIES' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           IF ZUSTAND = 1
               MOVE HIGH-VALUES TO KONTO
           ELSE
               ADD 1 TO N-ALT
               IF D-STATUS = 'G'
                   ADD 1 TO N-WEG
                   GO TO STAMM-LESEN.
           MOVE KONTO TO ALTER-SATZ.
       KARTE-LESEN.
           READ KARTEN INTO KARTE AT END MOVE HIGH-VALUES TO KARTE.
           IF C-NUMMER NOT GREATER VORIGE AND VORIGE NOT = HIGH-VALUES
               DISPLAY '*** FALSCHE REIHENFOLGE ' C-NUMMER
               MOVE 16 TO RETURN-CODE
               STOP RUN.
           MOVE C-NUMMER TO VORIGE.
       SCHLUSS.
           MOVE 'ZU' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           CLOSE KARTEN.
           MOVE N-ALT TO A-N.
           DISPLAY 'DARLEHEN BISHER    ' A-N.
           MOVE N-NEU TO A-N.
           DISPLAY 'NEUE DARLEHEN      ' A-N.
           MOVE N-AENDER TO A-N.
           DISPLAY 'GEAENDERTE KONTEN  ' A-N.
           MOVE N-WEG TO A-N.
           DISPLAY 'ZURUECKGEZAHLT     ' A-N.
           MOVE SUMME TO A-S.
           DISPLAY 'RESTSCHULD         ' A-S.
           IF N-FALSCH NOT = 0 MOVE 16 TO RETURN-CODE.
           STOP RUN.
