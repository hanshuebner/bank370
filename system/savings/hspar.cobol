       IDENTIFICATION DIVISION.
       PROGRAM-ID. HSPAR.
       REMARKS. NACH DEM ABENDLAUF: SUMMEN DER SPARKONTEN JE
                GESCHAEFTSSTELLE ALS KARTEN FUER DAS HAUPTBUCH.
                AUFGELOESTE KONTEN ZAEHLEN NICHT MIT.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT TAGK    ASSIGN TO UT-S-TAGK.
           SELECT SPARKTO ASSIGN TO UT-S-SPARKTO.
           SELECT SUMMEN  ASSIGN TO UT-S-SUMMEN.
       DATA DIVISION.
       FILE SECTION.
       FD  TAGK    LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS TSATZ.
       01  TSATZ.
           02  T-TAG           PICTURE X(6).
           02  FILLER          PICTURE X(74).
       FD  SPARKTO LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS KONTO.
       01  KONTO.
           02  K-NUMMER        PICTURE X(8).
           02  K-STELLE        PICTURE 99.
           02  K-KUNDE         PICTURE X(6).
           02  K-SALDO         PICTURE S9(9)V99.
           02  FILLER          PICTURE X(45).
           02  K-STATUS        PICTURE X.
           02  FILLER          PICTURE X(7).
       FD  SUMMEN  LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS AUSSATZ.
       01  AUSSATZ             PICTURE X(80).
       WORKING-STORAGE SECTION.
       77  G                   PICTURE S9(4) COMPUTATIONAL.
       77  G-N                 PICTURE S9(7) COMPUTATIONAL-3 VALUE +0.
       77  G-B                 PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE +0.
       77  A-N                 PICTURE Z.ZZZ.ZZ9.
       77  A-B                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
       01  TABELLE.
           02  ST OCCURS 15 TIMES.
               03  T-N         PICTURE S9(7) COMPUTATIONAL-3.
               03  T-B         PICTURE S9(13)V99 COMPUTATIONAL-3.
       01  AUS.
           02  FILLER          PICTURE XXX VALUE '200'.
           02  A-STELLE        PICTURE 99.
           02  A-TAG           PICTURE X(6).
           02  A-ZAHL          PICTURE 9(7).
           02  A-BETRAG        PICTURE S9(13)V99.
           02  FILLER          PICTURE X(47) VALUE SPACES.
       PROCEDURE DIVISION.
       ANFANG.
           PERFORM NULLEN VARYING G FROM 1 BY 1 UNTIL G GREATER 15.
           OPEN INPUT TAGK SPARKTO OUTPUT SUMMEN.
           READ TAGK AT END GO TO FALSCH.
           IF T-TAG NOT NUMERIC GO TO FALSCH.
           MOVE T-TAG TO A-TAG.
       LESEN.
           READ SPARKTO AT END GO TO FERTIG.
           IF K-STATUS = 'G' GO TO LESEN.
           MOVE K-STELLE TO G.
           IF G LESS 1 OR G GREATER 15 GO TO FALSCH.
           ADD 1 TO T-N (G).
           ADD K-SALDO TO T-B (G).
           GO TO LESEN.
       NULLEN.
           MOVE ZERO TO T-N (G) T-B (G).
       FERTIG.
           PERFORM STELLE-AUS VARYING G FROM 1 BY 1 UNTIL G GREATER 15.
           MOVE G-N TO A-N. MOVE G-B TO A-B.
           DISPLAY 'HAUPTBUCH 200 KONTEN ' A-N ' DM ' A-B.
           CLOSE TAGK SPARKTO SUMMEN.
           STOP RUN.
       STELLE-AUS.
           IF T-N (G) NOT = ZERO
               ADD T-N (G) TO G-N
               ADD T-B (G) TO G-B
               MOVE G TO A-STELLE
               MOVE T-N (G) TO A-ZAHL
               MOVE T-B (G) TO A-BETRAG
               WRITE AUSSATZ FROM AUS.
       FALSCH.
           DISPLAY '*** KEINE SUMMEN FUER DAS HAUPTBUCH'.
           MOVE 16 TO RETURN-CODE.
           STOP RUN.
