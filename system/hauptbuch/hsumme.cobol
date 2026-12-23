       IDENTIFICATION DIVISION.
       PROGRAM-ID. HSUMME.
       REMARKS. HAUPTBUCH, ERSTER TEIL. ZAEHLT EIN NEBENBUCH AUS:
                GIRO (G), DARLEHEN (D) ODER SPAREN (S), JE GESCHAEFTS-
                STELLE UND HAUPTBUCHKONTO EINE KARTE. DIE SUMMEN KOMMEN
                NUR AUS DEN STAEMMEN, NIE VON HAND.
                100 GIRO HABEN  200 SPAREN  310 GIRO SOLL
                320 PRIVATDARLEHEN  330 HYPOTHEKEN
                340 GESCHAEFTSDARLEHEN
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT WAHL    ASSIGN TO UT-S-WAHL.
           SELECT SPAREIN ASSIGN TO UT-S-SPAREIN.
           SELECT SUMMEN  ASSIGN TO UT-S-SUMMEN.
       DATA DIVISION.
       FILE SECTION.
       FD  WAHL    LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS WSATZ.
      *    NEBENBUCH G, D ODER S, TAG JJMMTT
       01  WSATZ.
           02  W-BUCH          PICTURE X.
           02  W-TAG           PICTURE X(6).
           02  FILLER          PICTURE X(73).
       FD  SPAREIN LABEL RECORDS ARE OMITTED BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS SSATZ.
       01  SSATZ.
           02  S-NUMMER        PICTURE X(8).
           02  S-STELLE        PICTURE 99.
           02  S-KUNDE         PICTURE X(6).
           02  S-SALDO         PICTURE S9(9)V99.
           02  FILLER          PICTURE X(45).
           02  S-STATUS        PICTURE X.
           02  FILLER          PICTURE X(7).
       FD  SUMMEN  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS AUSSATZ.
       01  AUSSATZ             PICTURE X(80).
       WORKING-STORAGE SECTION.
       77  WAS                 PICTURE X(8).
       77  ZUSTAND             PICTURE 9 VALUE 0.
       77  BUCH                PICTURE X.
       77  K                   PICTURE S9(4) COMPUTATIONAL.
       77  G                   PICTURE S9(4) COMPUTATIONAL.
       77  WERT                PICTURE S9(13)V99 COMPUTATIONAL-3.
       77  G-N                 PICTURE S9(7) COMPUTATIONAL-3.
       77  G-B                 PICTURE S9(13)V99 COMPUTATIONAL-3.
       77  A-N                 PICTURE Z.ZZZ.ZZ9.
       77  A-B                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
       01  KONTO.
           02  K-NUMMER        PICTURE X(8).
           02  K-STELLE        PICTURE 99.
           02  K-ART           PICTURE X.
           02  K-STATUS        PICTURE X.
           02  K-NAME          PICTURE X(30).
           02  K-SALDO         PICTURE S9(11)V99 COMPUTATIONAL-3.
           02  FILLER          PICTURE X(71).
       01  DARLEHEN REDEFINES KONTO.
           02  FILLER          PICTURE X(42).
           02  D-URSPRUNG      PICTURE S9(9)V99  COMPUTATIONAL-3.
           02  D-REST          PICTURE S9(9)V99  COMPUTATIONAL-3.
           02  FILLER          PICTURE X(66).
       01  NUMMERN             PICTURE X(18)
                                   VALUE '100200310320330340'.
       01  NUMMER-T REDEFINES NUMMERN.
           02  H-NR            PICTURE 999 OCCURS 6 TIMES.
       01  TABELLE.
           02  HK OCCURS 6 TIMES.
               03  ST OCCURS 15 TIMES.
                   04  T-N     PICTURE S9(7) COMPUTATIONAL-3.
                   04  T-B     PICTURE S9(13)V99 COMPUTATIONAL-3.
       01  AUS.
           02  A-KONTO         PICTURE 999.
           02  A-STELLE        PICTURE 99.
           02  A-TAG           PICTURE X(6).
           02  A-ZAHL          PICTURE 9(7).
           02  A-BETRAG        PICTURE S9(13)V99.
           02  FILLER          PICTURE X(47) VALUE SPACES.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT WAHL OUTPUT SUMMEN.
           READ WAHL AT END GO TO FALSCH.
           MOVE W-BUCH TO BUCH. MOVE W-TAG TO A-TAG.
           PERFORM NULLEN VARYING K FROM 1 BY 1 UNTIL K GREATER 6
               AFTER G FROM 1 BY 1 UNTIL G GREATER 15.
           IF BUCH = 'S' OPEN INPUT SPAREIN GO TO SPAREN.
           IF BUCH NOT = 'G' AND BUCH NOT = 'D' GO TO FALSCH.
           MOVE 'AUF' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           MOVE 'LIES' TO WAS.
       LESEN.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           IF ZUSTAND = 1 GO TO FERTIG.
           IF K-STATUS = 'G' GO TO LESEN.
           MOVE K-STELLE TO G.
           IF BUCH = 'D' GO TO DARL.
           MOVE K-SALDO TO WERT. MOVE 1 TO K.
           IF WERT LESS ZERO MOVE 3 TO K.
           PERFORM ZAEHLEN.
           GO TO LESEN.
       DARL.
           MOVE D-REST TO WERT. MOVE 4 TO K.
           IF K-ART = 'M' MOVE 5 TO K.
           IF K-ART = 'B' MOVE 6 TO K.
           PERFORM ZAEHLEN.
           GO TO LESEN.
       SPAREN.
           READ SPAREIN AT END CLOSE SPAREIN GO TO FERTIG.
           IF S-STATUS = 'G' GO TO SPAREN.
           MOVE S-STELLE TO G. MOVE S-SALDO TO WERT. MOVE 2 TO K.
           PERFORM ZAEHLEN.
           GO TO SPAREN.
       ZAEHLEN.
           IF G LESS 1 OR G GREATER 15
               DISPLAY '*** GESCHAEFTSSTELLE FALSCH ' KONTO
               GO TO FALSCH.
           ADD 1 TO T-N (K, G).
           ADD WERT TO T-B (K, G).
       NULLEN.
           MOVE ZERO TO T-N (K, G) T-B (K, G).
       FERTIG.
           PERFORM KONTO-AUS THRU KONTO-ENDE
               VARYING K FROM 1 BY 1 UNTIL K GREATER 6.
           CLOSE WAHL SUMMEN.
           STOP RUN.
       KONTO-AUS.
           MOVE ZERO TO G-N G-B.
           PERFORM STELLE-AUS VARYING G FROM 1 BY 1 UNTIL G GREATER 15.
           IF G-N = ZERO GO TO KONTO-ENDE.
           MOVE G-N TO A-N. MOVE G-B TO A-B.
           DISPLAY 'HAUPTBUCH ' H-NR (K) ' KONTEN ' A-N ' DM ' A-B.
       KONTO-ENDE.
           EXIT.
       STELLE-AUS.
           IF T-N (K, G) NOT = ZERO
               ADD T-N (K, G) TO G-N
               ADD T-B (K, G) TO G-B
               MOVE H-NR (K) TO A-KONTO
               MOVE G TO A-STELLE
               MOVE T-N (K, G) TO A-ZAHL
               MOVE T-B (K, G) TO A-BETRAG
               WRITE AUSSATZ FROM AUS.
       FALSCH.
           DISPLAY '*** KEINE SUMMEN FUER DAS HAUPTBUCH'.
           MOVE 16 TO RETURN-CODE.
           STOP RUN.
