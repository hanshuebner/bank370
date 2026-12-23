       IDENTIFICATION DIVISION.
       PROGRAM-ID. HBUCH.
       REMARKS. HAUPTBUCH, ZWEITER TEIL. UEBERNIMMT DIE SUMMEN DER
                NEBENBUECHER, BUCHT DIE BELEGE DER BUCHHALTUNG UND
                DRUCKT DIE BILANZ DES ABENDS. SOLL IST PLUS, HABEN
                MINUS. EIN BELEG OHNE GEGENSEITE WIRD NICHT GEBUCHT.
                WAS SICH IN DEN NEBENBUECHERN BEWEGT HAT, STEHT GEGEN
                DAS VERRECHNUNGSKONTO 900. ABENDS MUSS ES NULL SEIN.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT TAGK    ASSIGN TO UT-S-TAGK.
           SELECT ALT     ASSIGN TO UT-S-ALT.
           SELECT SUMMEN  ASSIGN TO UT-S-SUMMEN.
           SELECT BELEGE  ASSIGN TO UT-S-BELEGE.
           SELECT NEU     ASSIGN TO UT-S-NEU.
           SELECT LISTE   ASSIGN TO UT-S-LISTE.
       DATA DIVISION.
       FILE SECTION.
       FD  TAGK    LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS TSATZ.
       01  TSATZ.
           02  T-TAG           PICTURE X(6).
           02  FILLER          PICTURE X(74).
       FD  ALT     LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS ALT-SATZ.
       01  ALT-SATZ            PICTURE X(80).
       FD  SUMMEN  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS SSATZ.
       01  SSATZ.
           02  S-KONTO         PICTURE X(3).
           02  S-STELLE        PICTURE XX.
           02  S-TAG           PICTURE X(6).
           02  S-ZAHL          PICTURE 9(7).
           02  S-BETRAG        PICTURE S9(13)V99.
           02  FILLER          PICTURE X(47).
       FD  BELEGE  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS BSATZ.
      *    NACH BELEGNUMMERN SORTIERT
       01  BSATZ.
           02  B-NR            PICTURE X(6).
           02  B-KONTO         PICTURE X(3).
           02  B-SEITE         PICTURE X.
           02  B-BETRAG        PICTURE 9(13)V99.
           02  B-TEXT          PICTURE X(30).
           02  B-ERSTER        PICTURE X(4).
           02  B-ZWEITER       PICTURE X(4).
           02  FILLER          PICTURE X(17).
       FD  NEU     LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS NEU-SATZ.
       01  NEU-SATZ            PICTURE X(80).
       FD  LISTE   LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS ZEILE.
       01  ZEILE               PICTURE X(121).
       WORKING-STORAGE SECTION.
       77  N                   PICTURE S9(4) COMPUTATIONAL VALUE 0.
       77  I                   PICTURE S9(4) COMPUTATIONAL.
       77  P                   PICTURE S9(4) COMPUTATIONAL VALUE 0.
       77  J                   PICTURE S9(4) COMPUTATIONAL.
       77  V                   PICTURE S9(4) COMPUTATIONAL VALUE 0.
       77  N-BELEG             PICTURE S9(5) COMPUTATIONAL-3 VALUE 0.
       77  N-NICHT             PICTURE S9(5) COMPUTATIONAL-3 VALUE 0.
       77  SUMME               PICTURE S9(13)V99 COMPUTATIONAL-3.
       77  AKTIVA              PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  PASSIVA             PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  WERT                PICTURE S9(13)V99 COMPUTATIONAL-3.
       77  WARUM               PICTURE X(28).
       77  SUCHE               PICTURE X(3).
       77  LETZTE-NR           PICTURE X(6) VALUE LOW-VALUES.
       77  NR-NEU              PICTURE X(6).
       77  ERGEBNIS            PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  A-N                 PICTURE ZZ.ZZ9.
       77  A-B                 PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
       77  GRENZE              PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 100000,00.
      *    N = NEBENBUCH, H = VON HAND, V = VERRECHNUNG
       01  KONTO.
           02  K-NR            PICTURE X(3).
           02  K-ART           PICTURE X.
           02  K-NAME          PICTURE X(30).
           02  K-STAND         PICTURE S9(13)V99.
           02  K-TAG           PICTURE X(6).
           02  FILLER          PICTURE X(25).
       01  BUCH.
           02  HK OCCURS 90 TIMES.
               03  H-NR        PICTURE X(3).
               03  H-ART       PICTURE X.
               03  H-NAME      PICTURE X(30).
               03  H-STAND     PICTURE S9(13)V99 COMPUTATIONAL-3.
               03  H-SOLL      PICTURE S9(13)V99 COMPUTATIONAL-3.
               03  H-HABEN     PICTURE S9(13)V99 COMPUTATIONAL-3.
               03  H-AUS       PICTURE S9(13)V99 COMPUTATIONAL-3.
               03  H-DA        PICTURE X.
       01  POSTEN.
           02  PO OCCURS 50 TIMES.
               03  P-KONTO     PICTURE S9(4) COMPUTATIONAL.
               03  P-WERT      PICTURE S9(13)V99 COMPUTATIONAL-3.
       01  KOPF.
           02  FILLER          PICTURE X VALUE '1'.
           02  FILLER          PICTURE X(48) VALUE
               'EBERSBRUECKER BANK AG   HAUPTBUCH   ABEND VOM '.
           02  KO-TAG          PICTURE X(72).
       01  KOPF2.
           02  FILLER          PICTURE X(36) VALUE '0KONTO'.
           02  FILLER          PICTURE X(20) VALUE
               '      ALTER STAND'.
           02  FILLER          PICTURE X(20) VALUE
               '             SOLL'.
           02  FILLER          PICTURE X(20) VALUE
               '            HABEN'.
           02  FILLER          PICTURE X(25) VALUE
               '      NEUER STAND'.
       01  Z1.
           02  FILLER          PICTURE X VALUE SPACE.
           02  Z-NR            PICTURE X(4).
           02  Z-NAME          PICTURE X(31).
           02  Z-ALT           PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(3) VALUE SPACES.
           02  Z-SOLL          PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(3) VALUE SPACES.
           02  Z-HABEN         PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(3) VALUE SPACES.
           02  Z-NEU           PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(8) VALUE SPACES.
       01  Z2.
           02  FILLER          PICTURE X VALUE '0'.
           02  Z2-TEXT         PICTURE X(36).
           02  Z2-B            PICTURE Z.ZZZ.ZZZ.ZZ9,99-.
           02  FILLER          PICTURE X(67) VALUE SPACES.
       01  Z3.
           02  FILLER          PICTURE X(14) VALUE ' NICHT GEBUCHT'.
           02  FILLER          PICTURE X(8) VALUE ', BELEG '.
           02  Z3-NR           PICTURE X(8).
           02  Z3-WARUM        PICTURE X(91).
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT TAGK ALT SUMMEN BELEGE OUTPUT NEU LISTE.
           READ TAGK AT END GO TO FALSCH.
       KONTEN-LADEN.
           READ ALT INTO KONTO AT END GO TO KONTEN-DA.
           IF K-TAG NOT LESS T-TAG
               DISPLAY '*** DAS HAUPTBUCH STEHT SCHON AUF ' K-TAG
               GO TO FALSCH.
           ADD 1 TO N.
           IF N GREATER 90 DISPLAY '*** ZU VIELE KONTEN'
               GO TO FALSCH.
           MOVE K-NR TO H-NR (N). MOVE K-ART TO H-ART (N).
           MOVE K-NAME TO H-NAME (N). MOVE K-STAND TO H-STAND (N).
           MOVE ZERO TO H-SOLL (N) H-HABEN (N) H-AUS (N).
           MOVE 'N' TO H-DA (N).
           IF K-ART = 'V' MOVE N TO V.
           GO TO KONTEN-LADEN.
       KONTEN-DA.
           IF V = ZERO DISPLAY '*** KEIN VERRECHNUNGSKONTO'
               GO TO FALSCH.
       SUMMEN-LESEN.
           READ SUMMEN AT END GO TO SUMMEN-DA.
           IF S-TAG NOT = T-TAG
               DISPLAY '*** SUMMEN VOM ' S-TAG ', HEUTE IST ' T-TAG
               GO TO FALSCH.
           MOVE S-KONTO TO SUCHE. PERFORM SUCHEN THRU GESUCHT.
           IF I = ZERO OR H-ART (I) NOT = 'N'
               DISPLAY '*** KEIN NEBENBUCHKONTO ' S-KONTO
               GO TO FALSCH.
           MOVE 'J' TO H-DA (I).
      *    GUTHABEN DER KUNDEN SIND SCHULDEN DER BANK
           IF S-KONTO LESS '320' SUBTRACT S-BETRAG FROM H-AUS (I)
           ELSE ADD S-BETRAG TO H-AUS (I).
           GO TO SUMMEN-LESEN.
       SUMMEN-DA.
           PERFORM NEBENBUCH THRU NEBENBUCH-ENDE
               VARYING I FROM 1 BY 1 UNTIL I GREATER N.
           MOVE ZERO TO SUMME.
       BELEG-LESEN.
           READ BELEGE AT END MOVE HIGH-VALUES TO NR-NEU
               GO TO BELEG-WECHSEL.
           MOVE B-NR TO NR-NEU.
       BELEG-WECHSEL.
           IF NR-NEU NOT = LETZTE-NR AND P GREATER ZERO
               PERFORM BELEG-FERTIG THRU BELEG-ENDE.
           IF NR-NEU = HIGH-VALUES GO TO DRUCKEN.
           IF B-NR LESS LETZTE-NR
               DISPLAY '*** BELEGE NICHT SORTIERT ' B-NR
               GO TO FALSCH.
           IF B-NR NOT = LETZTE-NR MOVE SPACES TO WARUM.
           MOVE B-NR TO LETZTE-NR.
           MOVE B-KONTO TO SUCHE. PERFORM SUCHEN THRU GESUCHT.
           ADD 1 TO P.
           IF P GREATER 50 DISPLAY '*** BELEG ZU LANG ' B-NR
               GO TO FALSCH.
           IF I = ZERO MOVE 'KONTO UNBEKANNT' TO WARUM
               GO TO BELEG-LESEN.
           IF H-ART (I) = 'N'
               MOVE 'NUR AUS DEM NEBENBUCH' TO WARUM.
           IF B-BETRAG NOT NUMERIC
               MOVE 'BETRAG KEINE ZAHL' TO WARUM
               GO TO BELEG-LESEN.
           MOVE B-BETRAG TO WERT.
           IF WERT GREATER GRENZE AND
               (B-ZWEITER = SPACES OR B-ZWEITER = B-ERSTER)
               MOVE 'ZWEITE UNTERSCHRIFT FEHLT' TO WARUM.
           IF B-ERSTER = SPACES
               MOVE 'UNTERSCHRIFT FEHLT' TO WARUM.
           IF B-SEITE = 'H' MULTIPLY -1 BY WERT
           ELSE IF B-SEITE NOT = 'S'
               MOVE 'WEDER SOLL NOCH HABEN' TO WARUM.
           MOVE I TO P-KONTO (P). MOVE WERT TO P-WERT (P).
           ADD WERT TO SUMME.
           GO TO BELEG-LESEN.
       BELEG-FERTIG.
           IF WARUM = SPACES AND SUMME NOT = ZERO
               MOVE 'SOLL UND HABEN UNGLEICH' TO WARUM.
           IF WARUM = SPACES ADD 1 TO N-BELEG
               PERFORM POSTEN-BUCHEN VARYING J FROM 1 BY 1
                   UNTIL J GREATER P
           ELSE ADD 1 TO N-NICHT
               MOVE LETZTE-NR TO Z3-NR MOVE WARUM TO Z3-WARUM
               DISPLAY '*** BELEG ' LETZTE-NR ' ' WARUM
               WRITE ZEILE FROM Z3.
           MOVE ZERO TO P SUMME.
           MOVE SPACES TO WARUM.
       BELEG-ENDE.
           EXIT.
       POSTEN-BUCHEN.
           MOVE P-KONTO (J) TO I. MOVE P-WERT (J) TO WERT.
           PERFORM BUCHEN.
       BUCHEN.
           IF WERT LESS ZERO SUBTRACT WERT FROM H-HABEN (I)
           ELSE ADD WERT TO H-SOLL (I).
       NEBENBUCH.
           IF H-ART (I) NOT = 'N' GO TO NEBENBUCH-ENDE.
           IF H-DA (I) = 'N'
               DISPLAY '*** ES FEHLT DAS NEBENBUCH ' H-NR (I)
               GO TO FALSCH.
           SUBTRACT H-STAND (I) FROM H-AUS (I) GIVING WERT.
           PERFORM BUCHEN.
           IF WERT LESS ZERO SUBTRACT WERT FROM H-SOLL (V)
           ELSE ADD WERT TO H-HABEN (V).
       NEBENBUCH-ENDE.
           EXIT.
       SUCHEN.
           MOVE 1 TO I.
       SUCHEN-1.
           IF I GREATER N MOVE ZERO TO I GO TO GESUCHT.
           IF H-NR (I) = SUCHE GO TO GESUCHT.
           ADD 1 TO I.
           GO TO SUCHEN-1.
       GESUCHT.
           EXIT.
       DRUCKEN.
           MOVE T-TAG TO KO-TAG.
           WRITE ZEILE FROM KOPF.
           WRITE ZEILE FROM KOPF2.
           PERFORM KONTO-AUS VARYING I FROM 1 BY 1 UNTIL I GREATER N.
           IF ERGEBNIS LESS ZERO ADD ERGEBNIS TO PASSIVA
           ELSE ADD ERGEBNIS TO AKTIVA.
           MOVE 'ERGEBNIS DES JAHRES, GEWINN MINUS' TO Z2-TEXT.
           MOVE ERGEBNIS TO Z2-B. WRITE ZEILE FROM Z2.
           MOVE 'SUMME DER AKTIVA' TO Z2-TEXT. MOVE AKTIVA TO Z2-B.
           WRITE ZEILE FROM Z2.
           MOVE 'SUMME DER PASSIVA' TO Z2-TEXT. MOVE PASSIVA TO Z2-B.
           WRITE ZEILE FROM Z2.
           ADD AKTIVA PASSIVA GIVING WERT.
           MOVE N-BELEG TO A-N.
           DISPLAY 'BELEGE GEBUCHT        ' A-N.
           MOVE N-NICHT TO A-N.
           DISPLAY 'BELEGE NICHT GEBUCHT  ' A-N.
           MOVE ERGEBNIS TO A-B. DISPLAY 'ERGEBNIS     ' A-B.
           MOVE AKTIVA TO A-B. DISPLAY 'AKTIVA       ' A-B.
           MOVE PASSIVA TO A-B. DISPLAY 'PASSIVA      ' A-B.
           MOVE WERT TO A-B. DISPLAY 'UNTERSCHIED  ' A-B.
           ADD H-STAND (V) H-SOLL (V) GIVING SUMME.
           SUBTRACT H-HABEN (V) FROM SUMME.
           MOVE SUMME TO A-B. DISPLAY 'VERRECHNUNG  ' A-B.
           IF N-NICHT NOT = ZERO OR SUMME NOT = ZERO
               MOVE 4 TO RETURN-CODE.
           IF WERT NOT = ZERO MOVE 16 TO RETURN-CODE.
           CLOSE TAGK ALT SUMMEN BELEGE NEU LISTE.
           STOP RUN.
       KONTO-AUS.
           MOVE H-NR (I) TO Z-NR K-NR. MOVE H-NAME (I) TO Z-NAME K-NAME.
           MOVE H-ART (I) TO K-ART. MOVE H-STAND (I) TO Z-ALT.
           MOVE H-SOLL (I) TO Z-SOLL. MOVE H-HABEN (I) TO Z-HABEN.
           ADD H-STAND (I) H-SOLL (I) GIVING WERT.
           SUBTRACT H-HABEN (I) FROM WERT.
           MOVE WERT TO Z-NEU K-STAND. MOVE T-TAG TO K-TAG.
           IF H-NR (I) NOT LESS '600' AND H-NR (I) LESS '900'
               ADD WERT TO ERGEBNIS
           ELSE IF WERT LESS ZERO ADD WERT TO PASSIVA
           ELSE ADD WERT TO AKTIVA.
           WRITE ZEILE FROM Z1.
           WRITE NEU-SATZ FROM KONTO.
       FALSCH.
           DISPLAY '*** DAS HAUPTBUCH WIRD NICHT GEBUCHT'.
           MOVE 16 TO RETURN-CODE.
           STOP RUN.
