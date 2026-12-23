       IDENTIFICATION DIVISION.
       PROGRAM-ID. GIROABSL.
       REMARKS. VIERTELJAHRESABSCHLUSS. NACH DEM LETZTEN ABENDLAUF DES
                QUARTALS: ZINSEN AUS DEN ZAHLEN, DIE GIROBUCH TAG FUER
                TAG FUEHRT, UND GEBUEHREN. NEUER STAMM, ABRECHNUNG FUER
                JEDES KONTO. ZWEITER START BEGINNT VON VORN.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT SATZK   ASSIGN TO UT-S-SATZK.
           SELECT AUSZUG  ASSIGN TO UT-S-AUSZUG.
       DATA DIVISION.
       FILE SECTION.
       FD  SATZK   LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS SKARTE.
       01  SKARTE.
           02  D-TT            PICTURE 99.
           02  D-MM            PICTURE 99.
           02  D-JJ            PICTURE 99.
           02  SATZ-HABEN      PICTURE 99V99.
           02  SATZ-SOLL       PICTURE 99V99.
           02  GRUND-P         PICTURE 999V99.
           02  GRUND-B         PICTURE 999V99.
           02  JE-POSTEN-P     PICTURE 9V99.
           02  JE-POSTEN-B     PICTURE 9V99.
           02  FILLER          PICTURE X(50).
       FD  AUSZUG  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS AUSZUG-AUS.
       01  AUSZUG-AUS          PICTURE X(80).
       WORKING-STORAGE SECTION.
       77  WAS                 PICTURE X(8).
       77  ZUSTAND             PICTURE 9 VALUE 0.
       77  HEUTE               PICTURE S9(5) COMPUTATIONAL-3.
       77  TAGE                PICTURE S9(5) COMPUTATIONAL-3.
       77  ZNR                 PICTURE S9(5) COMPUTATIONAL-3.
       77  HABEN               PICTURE S9(9)V99 COMPUTATIONAL-3.
       77  SOLL                PICTURE S9(9)V99 COMPUTATIONAL-3.
       77  GEBUEHR             PICTURE S9(9)V99 COMPUTATIONAL-3.
       77  BETRAG              PICTURE S9(11)V99 COMPUTATIONAL-3.
       77  N-KONTEN            PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  S-ALT               PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  S-HABEN             PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  S-SOLL              PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  S-GEB               PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  S-NEU               PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  S-DIFF              PICTURE S9(13)V99 COMPUTATIONAL-3.
       77  A-N                 PICTURE ZZZ.ZZ9.
       77  A-S                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
       01  KOPF-Z.
           02  FILLER          PICTURE X(6) VALUE 'KONTO'.
           02  H-KONTO         PICTURE X(10).
           02  H-NAME          PICTURE X(30).
           02  FILLER          PICTURE X(18) VALUE ' ABRECHNUNG'.
       01  POSTEN-Z.
           02  P-DATUM.
               03  P-TT        PICTURE 99.
               03  FILLER      PICTURE X VALUE '.'.
               03  P-MM        PICTURE 99.
               03  FILLER      PICTURE X(3) VALUE '.'.
           02  P-TEXT          PICTURE X(28).
           02  P-BETRAG        PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(11) VALUE SPACES.
       01  ZSATZ.
           02  Z-STELLE        PICTURE 99.
           02  Z-KONTO         PICTURE X(8).
           02  Z-ZEILE         PICTURE 9(5).
           02  Z-VORSCHUB      PICTURE X.
           02  Z-TEXT          PICTURE X(64).
           COPY GIROKTO.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT SATZK OUTPUT AUSZUG.
           READ SATZK AT END DISPLAY '*** SATZKARTE FEHLT'
               MOVE 16 TO RETURN-CODE
               STOP RUN.
           COMPUTE HEUTE = D-JJ * 360 + (D-MM - 1) * 30 + D-TT.
           IF D-TT = 31 SUBTRACT 1 FROM HEUTE.
           MOVE D-TT TO P-TT.
           MOVE D-MM TO P-MM.
           MOVE 'AUF' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
       NAECHSTES-KONTO.
           MOVE 'LIES' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           IF ZUSTAND = 1 GO TO SCHLUSS.
           IF K-STATUS = 'G' GO TO SCHREIBEN.
           ADD 1 TO N-KONTEN.
           ADD K-SALDO TO S-ALT.
           COMPUTE TAGE = HEUTE - K-TAG.
           IF TAGE LESS ZERO
               DISPLAY '*** ABGERECHNET BIS NACH DEM STICHTAG '
                   K-NUMMER
               MOVE 16 TO RETURN-CODE
               STOP RUN.
           IF K-SALDO GREATER ZERO
               COMPUTE K-HABENZAHL = K-HABENZAHL + K-SALDO * 100 * TAGE
           ELSE
               COMPUTE K-SOLLZAHL = K-SOLLZAHL - K-SALDO * 100 * TAGE.
      *    ZAHL = PFENNIG MAL TAGE, SATZ IN PROZENT, ERGEBNIS IN DM
           COMPUTE HABEN ROUNDED = K-HABENZAHL * SATZ-HABEN / 3600000.
           COMPUTE SOLL ROUNDED = K-SOLLZAHL * SATZ-SOLL / 3600000.
           IF K-ART = 'B'
               COMPUTE GEBUEHR = GRUND-B + K-POSTEN * JE-POSTEN-B
           ELSE
               COMPUTE GEBUEHR = GRUND-P + K-POSTEN * JE-POSTEN-P.
           MOVE ZERO TO ZNR.
           MOVE K-STELLE TO Z-STELLE.
           MOVE K-NUMMER TO Z-KONTO H-KONTO.
           MOVE K-NAME TO H-NAME.
           MOVE KOPF-Z TO Z-TEXT.
           PERFORM ZEILE-SCHREIBEN.
           MOVE 'SALDO' TO P-TEXT.
           MOVE K-SALDO TO P-BETRAG.
           PERFORM POSTEN-SCHREIBEN.
           MOVE 'HABENZINSEN' TO P-TEXT.
           MOVE HABEN TO P-BETRAG.
           IF HABEN NOT = ZERO PERFORM POSTEN-SCHREIBEN.
           MOVE 'SOLLZINSEN' TO P-TEXT.
           COMPUTE BETRAG = ZERO - SOLL.
           MOVE BETRAG TO P-BETRAG.
           IF SOLL NOT = ZERO PERFORM POSTEN-SCHREIBEN.
           MOVE 'KONTOFUEHRUNG' TO P-TEXT.
           COMPUTE BETRAG = ZERO - GEBUEHR.
           MOVE BETRAG TO P-BETRAG.
           PERFORM POSTEN-SCHREIBEN.
           ADD HABEN TO S-HABEN.
           ADD SOLL TO S-SOLL.
           ADD GEBUEHR TO S-GEB.
           COMPUTE K-SALDO = K-SALDO + HABEN - SOLL - GEBUEHR.
           MOVE 'NEUER SALDO' TO P-TEXT.
           MOVE K-SALDO TO P-BETRAG.
           PERFORM POSTEN-SCHREIBEN.
           ADD K-SALDO TO S-NEU.
           MOVE ZERO TO K-HABENZAHL K-SOLLZAHL K-POSTEN.
           MOVE HEUTE TO K-TAG.
       SCHREIBEN.
           MOVE 'SCHREIB' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           GO TO NAECHSTES-KONTO.
       POSTEN-SCHREIBEN.
           MOVE POSTEN-Z TO Z-TEXT.
           PERFORM ZEILE-SCHREIBEN.
       ZEILE-SCHREIBEN.
           ADD 1 TO ZNR.
           MOVE ZNR TO Z-ZEILE.
           MOVE SPACE TO Z-VORSCHUB.
           IF ZNR = 1 MOVE '-' TO Z-VORSCHUB.
           WRITE AUSZUG-AUS FROM ZSATZ.
       SCHLUSS.
           MOVE 'ZU' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           CLOSE SATZK AUSZUG.
           MOVE N-KONTEN TO A-N.
           MOVE S-ALT TO A-S.
           DISPLAY 'ALTER BESTAND    ' A-N ' ' A-S.
           MOVE S-HABEN TO A-S.
           DISPLAY 'HABENZINSEN              ' A-S.
           MOVE S-SOLL TO A-S.
           DISPLAY 'SOLLZINSEN               ' A-S.
           MOVE S-GEB TO A-S.
           DISPLAY 'GEBUEHREN                ' A-S.
           MOVE S-NEU TO A-S.
           DISPLAY 'NEUER BESTAND            ' A-S.
           COMPUTE S-DIFF = S-ALT + S-HABEN - S-SOLL - S-GEB - S-NEU.
           MOVE S-DIFF TO A-S.
           DISPLAY 'DIFFERENZ                ' A-S.
           STOP RUN.
