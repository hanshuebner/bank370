       IDENTIFICATION DIVISION.
       PROGRAM-ID. KASSTAG.
       REMARKS. VORFUEHRUNG. EIN TAG AN DEN SCHALTERN NACH
                ZWEIGSTELLEN, AUS DEM JOURNAL DES KASSENPROGRAMMS.
                EINGABE  GIRO  NUR GIROKONTEN
                         SPAR  NUR SPARKONTEN
                         TAG   DER GANZE TAG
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
           02  FRAGE-WORT      PICTURE X(4).
           02  FILLER          PICTURE X(76).
       FD  SUMMEN  LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS SSATZ.
       01  SSATZ.
           02  S-STELLE        PICTURE XX.
           02  S-ART       PICTURE X.
           02  S-NAME          PICTURE X(20).
           02  S-EIN-ZAHL      PICTURE 9(7).
           02  S-EIN           PICTURE 9(13)V99.
           02  S-AUS-ZAHL      PICTURE 9(7).
           02  S-AUS           PICTURE 9(13)V99.
           02  FILLER          PICTURE X(13).
       WORKING-STORAGE SECTION.
       77  WAHL            PICTURE X.
       77  ALT             PICTURE XX.
       77  LEER            PICTURE X VALUE SPACE.
       77  REST            PICTURE S9(13)V99 COMPUTATIONAL-3.
       01  STELLE.
           02  N-NAME          PICTURE X(20).
           02  N-EIN-ZAHL      PICTURE S9(7) COMPUTATIONAL-3.
           02  N-EIN           PICTURE S9(13)V99 COMPUTATIONAL-3.
           02  N-AUS-ZAHL      PICTURE S9(7) COMPUTATIONAL-3.
           02  N-AUS           PICTURE S9(13)V99 COMPUTATIONAL-3.
       01  GESAMT.
           02  G-EIN-ZAHL      PICTURE S9(7) COMPUTATIONAL-3.
           02  G-EIN           PICTURE S9(13)V99 COMPUTATIONAL-3.
           02  G-AUS-ZAHL      PICTURE S9(7) COMPUTATIONAL-3.
           02  G-AUS           PICTURE S9(13)V99 COMPUTATIONAL-3.
       01  KOPF.
           02  FILLER          PICTURE X(20) VALUE 'ZWEIGSTELLE'.
           02  FILLER          PICTURE X(8) VALUE ' EINZAHL'.
           02  FILLER          PICTURE X(13) VALUE '           DM'.
           02  FILLER          PICTURE X(8) VALUE ' AUSZAHL'.
           02  FILLER          PICTURE X(13) VALUE '           DM'.
           02  FILLER          PICTURE X(14) VALUE '    BARGELD DM'.
       01  ZEILE.
           02  Z-NAME          PICTURE X(20).
           02  Z-EIN-ZAHL      PICTURE ZZZZ.ZZ9.
           02  Z-EIN           PICTURE ZZZZZ.ZZZ.ZZ9.
           02  Z-AUS-ZAHL      PICTURE ZZZZ.ZZ9.
           02  Z-AUS           PICTURE ZZZZZ.ZZZ.ZZ9.
           02  Z-REST          PICTURE ZZZZZ.ZZZ.ZZ9-.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT FRAGEN.
       FRAGE.
           DISPLAY 'GIRO, SPAR ODER TAG = BEIDE ZUSAMMEN; END = ENDE'.
           READ FRAGEN AT END GO TO SCHLUSS.
           IF FRAGE-WORT = 'END ' OR 'end ' GO TO SCHLUSS.
           MOVE SPACE TO WAHL.
           IF FRAGE-WORT = 'GIRO' OR 'giro' MOVE 'G' TO WAHL.
           IF FRAGE-WORT = 'SPAR' OR 'spar' MOVE 'S' TO WAHL.
           IF FRAGE-WORT = 'TAG ' OR 'tag ' MOVE 'T' TO WAHL.
           IF WAHL = SPACE DISPLAY 'NICHT VERSTANDEN' GO TO FRAGE.
           MOVE ZERO TO G-EIN-ZAHL G-EIN G-AUS-ZAHL G-AUS.
           MOVE SPACES TO ALT.
           DISPLAY KOPF.
           OPEN INPUT SUMMEN.
       LESEN.
           READ SUMMEN AT END GO TO ZUSAMMEN.
           IF S-STELLE = ALT GO TO ADDIEREN.
           IF ALT NOT = SPACES PERFORM EINE-ZEILE.
           MOVE S-STELLE TO ALT.
           MOVE S-NAME TO N-NAME.
           MOVE ZERO TO N-EIN-ZAHL N-EIN N-AUS-ZAHL N-AUS.
       ADDIEREN.
           IF WAHL NOT = 'T' AND WAHL NOT = S-ART GO TO LESEN.
           ADD S-EIN-ZAHL TO N-EIN-ZAHL G-EIN-ZAHL.
           ADD S-EIN TO N-EIN G-EIN.
           ADD S-AUS-ZAHL TO N-AUS-ZAHL G-AUS-ZAHL.
           ADD S-AUS TO N-AUS G-AUS.
           GO TO LESEN.
       ZUSAMMEN.
           PERFORM EINE-ZEILE.
           CLOSE SUMMEN.
           MOVE 'ZUSAMMEN' TO N-NAME.
           MOVE G-EIN-ZAHL TO N-EIN-ZAHL.
           MOVE G-EIN TO N-EIN.
           MOVE G-AUS-ZAHL TO N-AUS-ZAHL.
           MOVE G-AUS TO N-AUS.
           PERFORM EINE-ZEILE.
           DISPLAY LEER.
           GO TO FRAGE.
       EINE-ZEILE.
           MOVE N-NAME TO Z-NAME.
           MOVE N-EIN-ZAHL TO Z-EIN-ZAHL.
           MOVE N-EIN TO Z-EIN.
           MOVE N-AUS-ZAHL TO Z-AUS-ZAHL.
           MOVE N-AUS TO Z-AUS.
           COMPUTE REST = N-EIN - N-AUS.
           MOVE REST TO Z-REST.
           DISPLAY ZEILE.
       SCHLUSS.
           CLOSE FRAGEN.
           STOP RUN.
