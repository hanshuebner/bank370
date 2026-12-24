       IDENTIFICATION DIVISION.
       PROGRAM-ID. ZINSFRAG.
       REMARKS. VORFUEHRUNG. WAS KOSTET EIN SPARZINS IM JAHR.
                EINGABE  4,50        EIN SATZ FUER ALLE
                EINGABE  4,50 5,00   ZWEITER SATZ AB 10.000 DM,
                                     FUER DAS GANZE GUTHABEN.
                EINGABE  FIL         DASSELBE NACH ZWEIGSTELLEN
                DIE GUTHABEN BLEIBEN DABEI WIE SIE SIND.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-360.
       OBJECT-COMPUTER. IBM-360.
       SPECIAL-NAMES. DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FRAGEN ASSIGN TO UT-S-FRAGEN.
           SELECT SUMMEN ASSIGN TO UT-S-SUMMEN.
       DATA DIVISION.
       FILE SECTION.
       FD  FRAGEN  LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS FSATZ.
       01  FSATZ.
           02  F-1.
               03  F-1-DM      PICTURE X.
               03  F-1-KOMMA   PICTURE X.
               03  F-1-PF      PICTURE XX.
           02  F-ZWISCHEN      PICTURE X.
           02  F-2.
               03  F-2-DM      PICTURE X.
               03  F-2-KOMMA   PICTURE X.
               03  F-2-PF      PICTURE XX.
           02  F-REST          PICTURE X(71).
       FD  SUMMEN  LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS SSATZ.
       01  SSATZ.
           02  S-STELLE        PICTURE XX.
           02  S-GROESSE       PICTURE 9.
           02  S-NAME          PICTURE X(20).
           02  S-TEXT          PICTURE X(24).
           02  S-ANZAHL        PICTURE 9(7).
           02  S-BETRAG        PICTURE S9(13)V99.
           02  FILLER          PICTURE X(11).
       WORKING-STORAGE SECTION.
       77  HEUTE           PICTURE 9V99 VALUE 4,50.
       77  SATZ            PICTURE 9V99.
       77  KOSTEN          PICTURE S9(11)V99 COMPUTATIONAL-3.
       77  JETZT           PICTURE S9(11)V99 COMPUTATIONAL-3.
       77  I               PICTURE 99 COMPUTATIONAL.
       77  ZAHL-GESAMT     PICTURE 9(7) COMPUTATIONAL-3.
       77  BETRAG-GESAMT   PICTURE S9(13)V99 COMPUTATIONAL-3.
       77  NEU-GESAMT      PICTURE S9(11)V99 COMPUTATIONAL-3.
       77  JETZT-GESAMT    PICTURE S9(11)V99 COMPUTATIONAL-3.
       77  LEER            PICTURE X VALUE SPACE.
       77  GERECHNET       PICTURE X VALUE 'N'.
       01  SATZ-1-X.
           02  SX-DM           PICTURE X.
           02  SX-PF           PICTURE XX.
       01  SATZ-1 REDEFINES SATZ-1-X PICTURE 9V99.
       01  SATZ-2-X.
           02  SY-DM           PICTURE X.
           02  SY-PF           PICTURE XX.
       01  SATZ-2 REDEFINES SATZ-2-X PICTURE 9V99.
      *    1 BIS 5 GROESSE, 6 BIS 20 ZWEIGSTELLE
       01  TAFEL.
           02  T-ZEILE OCCURS 20 TIMES.
               03  T-NAME      PICTURE X(24).
               03  T-ANZAHL    PICTURE 9(7) COMPUTATIONAL-3.
               03  T-BETRAG    PICTURE S9(13)V99 COMPUTATIONAL-3.
               03  T-JETZT     PICTURE S9(11)V99 COMPUTATIONAL-3.
               03  T-NEU       PICTURE S9(11)V99 COMPUTATIONAL-3.
       01  KOPF.
           02  FILLER          PICTURE X(24) VALUE 'GUTHABEN IN DM'.
           02  FILLER          PICTURE X(9) VALUE '   KONTEN'.
           02  FILLER          PICTURE X(14) VALUE '      GUTHABEN'.
           02  FILLER          PICTURE X(13) VALUE '  ZINS HEUTE '.
           02  FILLER          PICTURE X(13) VALUE '    ZINS NEU '.
       01  ZEILE.
           02  Z-NAME          PICTURE X(24).
           02  Z-ANZAHL        PICTURE Z.ZZZ.ZZ9.
           02  Z-BETRAG        PICTURE ZZ.ZZZ.ZZZ.ZZ9.
           02  Z-JETZT         PICTURE ZZZZ.ZZZ.ZZ9-.
           02  Z-NEU           PICTURE ZZZZ.ZZZ.ZZ9-.
       01  ZEILE-MEHR.
           02  FILLER          PICTURE X(34) VALUE
               'MEHRKOSTEN IM JAHR (MINUS SPART):'.
           02  Z-MEHR          PICTURE ZZZ.ZZZ.ZZ9-.
           02  FILLER          PICTURE X(4) VALUE ' DM'.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT FRAGEN.
       FRAGE.
           DISPLAY 'SATZ, Z.B. 4,50 ODER 4,50 5,00; FIL = NACH '
               'ZWEIGSTELLEN; END = ENDE'.
           READ FRAGEN AT END GO TO SCHLUSS.
           IF F-1 = 'END ' OR F-1 = 'end ' GO TO SCHLUSS.
           IF F-1 = 'FIL ' OR F-1 = 'fil ' GO TO FILIALEN.
           IF F-1-DM NOT NUMERIC OR F-1-PF NOT NUMERIC
               OR F-1-KOMMA NOT = ',' GO TO FALSCH.
           IF F-ZWISCHEN NOT = SPACE OR F-REST NOT = SPACES
               GO TO FALSCH.
           MOVE F-1-DM TO SX-DM.
           MOVE F-1-PF TO SX-PF.
           MOVE SATZ-1-X TO SATZ-2-X.
           IF F-2 = SPACES GO TO RECHNEN.
           IF F-2-DM NOT NUMERIC OR F-2-PF NOT NUMERIC
               OR F-2-KOMMA NOT = ',' GO TO FALSCH.
           MOVE F-2-DM TO SY-DM.
           MOVE F-2-PF TO SY-PF.
       RECHNEN.
           PERFORM NULLEN VARYING I FROM 1 BY 1 UNTIL I > 20.
           MOVE ZERO TO ZAHL-GESAMT BETRAG-GESAMT
               NEU-GESAMT JETZT-GESAMT.
           MOVE 5 TO I.
           OPEN INPUT SUMMEN.
       LESEN.
           READ SUMMEN AT END GO TO ZEIGEN.
           MOVE SATZ-1 TO SATZ.
           IF S-GROESSE > 3 MOVE SATZ-2 TO SATZ.
           COMPUTE KOSTEN ROUNDED = S-BETRAG * SATZ / 100.
           COMPUTE JETZT ROUNDED = S-BETRAG * HEUTE / 100.
           IF S-GROESSE = 1 ADD 1 TO I.
           MOVE S-NAME TO T-NAME (I).
           MOVE S-TEXT TO T-NAME (S-GROESSE).
           ADD S-ANZAHL TO T-ANZAHL (I) T-ANZAHL (S-GROESSE)
               ZAHL-GESAMT.
           ADD S-BETRAG TO T-BETRAG (I) T-BETRAG (S-GROESSE)
               BETRAG-GESAMT.
           ADD JETZT TO T-JETZT (I) T-JETZT (S-GROESSE)
               JETZT-GESAMT.
           ADD KOSTEN TO T-NEU (I) T-NEU (S-GROESSE)
               NEU-GESAMT.
           GO TO LESEN.
       ZEIGEN.
           CLOSE SUMMEN.
           MOVE 'J' TO GERECHNET.
           DISPLAY KOPF.
           PERFORM EINE-ZEILE VARYING I FROM 1 BY 1 UNTIL I > 5.
       ZUSAMMEN.
           MOVE 'ZUSAMMEN' TO Z-NAME.
           MOVE ZAHL-GESAMT TO Z-ANZAHL.
           MOVE BETRAG-GESAMT TO Z-BETRAG.
           MOVE JETZT-GESAMT TO Z-JETZT.
           MOVE NEU-GESAMT TO Z-NEU.
           DISPLAY ZEILE.
           COMPUTE KOSTEN = NEU-GESAMT - JETZT-GESAMT.
           MOVE KOSTEN TO Z-MEHR.
           DISPLAY ZEILE-MEHR.
           DISPLAY LEER.
           GO TO FRAGE.
       FILIALEN.
           IF GERECHNET = 'N' DISPLAY 'ZUERST EINEN SATZ' GO TO FRAGE.
           DISPLAY KOPF.
           PERFORM EINE-ZEILE VARYING I FROM 6 BY 1 UNTIL I > 20.
           GO TO ZUSAMMEN.
       NULLEN.
           MOVE ZERO TO T-ANZAHL (I) T-BETRAG (I)
               T-JETZT (I) T-NEU (I).
       EINE-ZEILE.
           MOVE T-NAME (I) TO Z-NAME.
           MOVE T-ANZAHL (I) TO Z-ANZAHL.
           MOVE T-BETRAG (I) TO Z-BETRAG.
           MOVE T-JETZT (I) TO Z-JETZT.
           MOVE T-NEU (I) TO Z-NEU.
           DISPLAY ZEILE.
       FALSCH.
           DISPLAY 'NICHT VERSTANDEN'.
           GO TO FRAGE.
       SCHLUSS.
           CLOSE FRAGEN.
           STOP RUN.
