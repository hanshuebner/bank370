       IDENTIFICATION DIVISION.
       PROGRAM-ID. HKONTO.
       REMARKS. VORFUEHRUNG. AUSKUNFT AUS DEM HAUPTBUCH: BILANZ,
                ERGEBNIS ODER DIE LETZTEN ABENDE EINES KONTOS.
                SOLL IST PLUS, HABEN IST MINUS.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-360.
       OBJECT-COMPUTER. IBM-360.
       SPECIAL-NAMES. DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FRAGEN ASSIGN TO UT-S-FRAGEN.
           SELECT KONTEN ASSIGN TO UT-S-KONTEN.
           SELECT ABENDE ASSIGN TO UT-S-ABENDE.
       DATA DIVISION.
       FILE SECTION.
       FD  FRAGEN  LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS FSATZ.
       01  FSATZ.
           02  F-WAS           PICTURE X(3).
           02  FILLER          PICTURE X(77).
       FD  KONTEN  LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS KSATZ.
      *    ART: A AKTIVA, P PASSIVA, E ERGEBNIS DES JAHRES
       01  KSATZ.
           02  K-NR            PICTURE X(3).
           02  K-ART           PICTURE X.
           02  K-NAME          PICTURE X(30).
           02  K-ANFANG        PICTURE S9(13)V99.
           02  K-STAND         PICTURE S9(13)V99.
           02  FILLER          PICTURE X(16).
       FD  ABENDE  LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS ASATZ.
       01  ASATZ.
           02  A-NR            PICTURE X(3).
           02  A-TT            PICTURE XX.
           02  A-MM            PICTURE XX.
           02  A-SOLL          PICTURE S9(13)V99.
           02  A-HABEN         PICTURE S9(13)V99.
           02  A-STAND         PICTURE S9(13)V99.
           02  FILLER          PICTURE X(28).
       WORKING-STORAGE SECTION.
       77  SUMME-1         PICTURE S9(13)V99 COMPUTATIONAL-3.
       77  SUMME-2         PICTURE S9(13)V99 COMPUTATIONAL-3.
       77  WELCHE          PICTURE X.
       77  DA              PICTURE X.
       77  LEER            PICTURE X VALUE SPACE.
       01  KOPF-1.
           02  FILLER          PICTURE X(34) VALUE SPACES.
           02  FILLER          PICTURE X(20) VALUE
               '          31. MAERZ '.
           02  FILLER          PICTURE X(20) VALUE
               '          29. APRIL '.
       01  KOPF-2.
           02  FILLER          PICTURE X(8) VALUE 'ABEND'.
           02  FILLER          PICTURE X(20) VALUE
               '               SOLL '.
           02  FILLER          PICTURE X(20) VALUE
               '              HABEN '.
           02  FILLER          PICTURE X(20) VALUE
               '              STAND '.
       01  ZEILE-1.
           02  Z-NR            PICTURE X(4).
           02  Z-NAME          PICTURE X(30).
           02  Z-1             PICTURE ZZZZ.ZZZ.ZZZ.ZZ9,99-.
           02  Z-2             PICTURE ZZZZ.ZZZ.ZZZ.ZZ9,99-.
       01  ZEILE-2.
           02  Y-TT            PICTURE XX.
           02  FILLER          PICTURE X VALUE '.'.
           02  Y-MM            PICTURE XX.
           02  FILLER          PICTURE X(3) VALUE '.  '.
           02  Y-1             PICTURE ZZZZ.ZZZ.ZZZ.ZZZ,ZZ-.
           02  Y-2             PICTURE ZZZZ.ZZZ.ZZZ.ZZZ,ZZ-.
           02  Y-3             PICTURE ZZZZ.ZZZ.ZZZ.ZZ9,99-.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT FRAGEN.
       FRAGE.
           DISPLAY 'AKT, PAS, ERG ODER KONTONUMMER; END = ENDE'.
           READ FRAGEN AT END GO TO SCHLUSS.
           IF F-WAS = 'END' OR F-WAS = 'end' GO TO SCHLUSS.
           MOVE SPACE TO WELCHE.
           IF F-WAS = 'AKT' OR F-WAS = 'akt' MOVE 'A' TO WELCHE.
           IF F-WAS = 'PAS' OR F-WAS = 'pas' MOVE 'P' TO WELCHE.
           IF F-WAS = 'ERG' OR F-WAS = 'erg' MOVE 'E' TO WELCHE.
           MOVE ZERO TO SUMME-1 SUMME-2.
           MOVE 'N' TO DA.
           OPEN INPUT KONTEN.
           DISPLAY KOPF-1.
       KONTO-LESEN.
           READ KONTEN AT END GO TO KONTO-ENDE.
           IF K-ART NOT = WELCHE AND K-NR NOT = F-WAS
               GO TO KONTO-LESEN.
           MOVE 'J' TO DA.
           MOVE K-NR TO Z-NR.
           MOVE K-NAME TO Z-NAME.
           MOVE K-ANFANG TO Z-1.
           MOVE K-STAND TO Z-2.
           DISPLAY ZEILE-1.
           ADD K-ANFANG TO SUMME-1.
           ADD K-STAND TO SUMME-2.
           GO TO KONTO-LESEN.
       KONTO-ENDE.
           CLOSE KONTEN.
           IF DA = 'N' DISPLAY 'KEIN SOLCHES KONTO' GO TO FERTIG.
           IF WELCHE = SPACE GO TO EIN-KONTO.
           MOVE SPACES TO Z-NR.
           MOVE 'ZUSAMMEN' TO Z-NAME.
           MOVE SUMME-1 TO Z-1.
           MOVE SUMME-2 TO Z-2.
           DISPLAY ZEILE-1.
           GO TO FERTIG.
       EIN-KONTO.
           DISPLAY KOPF-2.
           OPEN INPUT ABENDE.
       ABEND-LESEN.
           READ ABENDE AT END GO TO ABEND-ENDE.
           IF A-NR NOT = F-WAS GO TO ABEND-LESEN.
           MOVE A-TT TO Y-TT.
           MOVE A-MM TO Y-MM.
           MOVE A-SOLL TO Y-1.
           MOVE A-HABEN TO Y-2.
           MOVE A-STAND TO Y-3.
           DISPLAY ZEILE-2.
           GO TO ABEND-LESEN.
       ABEND-ENDE.
           CLOSE ABENDE.
       FERTIG.
           DISPLAY LEER.
           GO TO FRAGE.
       SCHLUSS.
           CLOSE FRAGEN.
           STOP RUN.
