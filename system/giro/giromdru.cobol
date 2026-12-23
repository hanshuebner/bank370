       IDENTIFICATION DIVISION.
       PROGRAM-ID. GIROMDRU.
       REMARKS. MORGENLISTE, TEIL 2: DRUCKT DIE ZEILEN VON GIROMORG,
                FUER JEDE FILIALE EIGENE BLAETTER. UNBEKANNTE KONTEN
                (STELLE 00) BEKOMMT DER ZAHLUNGSVERKEHR.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           C01 IS NEUE-SEITE
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT ZEILEN  ASSIGN TO UT-S-ZEILEN.
           SELECT LISTE   ASSIGN TO UT-S-LISTE.
       DATA DIVISION.
       FILE SECTION.
       FD  ZEILEN  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS ZEILE.
       01  ZEILE.
           02  Z-STELLE        PICTURE 99.
           02  Z-KONTO         PICTURE X(8).
           02  Z-BELEG         PICTURE 9(8).
           02  Z-ART           PICTURE 99.
           02  Z-NAME          PICTURE X(30).
           02  Z-BETRAG        PICTURE S9(9)V99.
           02  Z-SALDO         PICTURE S9(11)V99.
           02  Z-LIMIT         PICTURE S9(9)V99.
           02  Z-UEBER         PICTURE S9(11)V99.
           02  Z-WER           PICTURE X.
           02  Z-FRUEHER       PICTURE 9(3).
           02  Z-DATUM.
               03  Z-JJ        PICTURE 99.
               03  Z-MM        PICTURE 99.
               03  Z-TT        PICTURE 99.
           02  Z-SNR           PICTURE X(8).
           02  FILLER          PICTURE X(4).
       FD  LISTE   LABEL RECORDS ARE OMITTED
           RECORDING MODE IS F  DATA RECORD IS LZEILE.
       01  LZEILE              PICTURE X(133).
       WORKING-STORAGE SECTION.
       77  STELLE              PICTURE 99 VALUE 99.
       77  AUF-SEITE           PICTURE S9(5) COMPUTATIONAL-3 VALUE 0.
       77  N                   PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-ALLE              PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  SUMME               PICTURE S9(11)V99 COMPUTATIONAL-3
                               VALUE 0.
       77  A-N                 PICTURE Z(6)9.
       01  ART-NAMEN.
           02  FILLER PICTURE X(13) VALUE 'EINZAHLUNG'.
           02  FILLER PICTURE X(13) VALUE 'GUTSCHRIFT'.
           02  FILLER PICTURE X(13) VALUE 'LOHN'.
           02  FILLER PICTURE X(13) VALUE 'RENTE'.
           02  FILLER PICTURE X(13) VALUE 'SCHECKEINR.'.
           02  FILLER PICTURE X(13) VALUE 'AUSLAND EING.'.
           02  FILLER PICTURE X(13) VALUE 'AUSZAHLUNG'.
           02  FILLER PICTURE X(13) VALUE 'UEBERWEISUNG'.
           02  FILLER PICTURE X(13) VALUE 'DAUERAUFTRAG'.
           02  FILLER PICTURE X(13) VALUE 'LASTSCHRIFT'.
           02  FILLER PICTURE X(13) VALUE 'EC-SCHECK'.
           02  FILLER PICTURE X(13) VALUE 'V-SCHECK'.
           02  FILLER PICTURE X(13) VALUE 'BARSCHECK'.
           02  FILLER PICTURE X(13) VALUE 'LOHN SAMMEL'.
           02  FILLER PICTURE X(13) VALUE 'FINANZAMT'.
           02  FILLER PICTURE X(13) VALUE 'KRANKENKASSE'.
           02  FILLER PICTURE X(13) VALUE 'RATE'.
           02  FILLER PICTURE X(13) VALUE 'AUSLAND ZAHL.'.
           02  FILLER PICTURE X(13) VALUE 'REISEZAHLUNG'.
           02  FILLER PICTURE X(13) VALUE 'RUECKSCHECK'.
           02  FILLER PICTURE X(13) VALUE 'ABSCHLUSS'.
           02  FILLER PICTURE X(13) VALUE 'SCHECKGEBUEHR'.
       01  ARTEN REDEFINES ART-NAMEN.
           02  ART-NAME        PICTURE X(13) OCCURS 22 TIMES.
       01  KOPF1.
           02  FILLER          PICTURE X VALUE SPACE.
           02  FILLER          PICTURE X(48) VALUE
               'EBERSBRUECKER BANK AG   NICHT BEZAHLT AM ABEND'.
           02  H-TT            PICTURE 99.
           02  FILLER          PICTURE X VALUE '.'.
           02  H-MM            PICTURE 99.
           02  FILLER          PICTURE X VALUE '.'.
           02  H-JJ            PICTURE 99.
           02  FILLER          PICTURE X(5) VALUE SPACES.
           02  H-WO            PICTURE X(20).
           02  H-STELLE        PICTURE Z9 BLANK WHEN ZERO.
           02  FILLER          PICTURE X(49) VALUE SPACES.
       01  KOPF2.
           02  FILLER          PICTURE X VALUE SPACE.
           02  FILLER          PICTURE X(33) VALUE
               'BIS 10 UHR UNTERSCHREIBEN. OHNE A'.
           02  FILLER          PICTURE X(33) VALUE
               'NTWORT: NEIN.  F FILIALE K KREDIT'.
           02  FILLER          PICTURE X(33) VALUE
               ' L LEITER Z ZAHLUNGSVERK. G GEDEC'.
           02  FILLER          PICTURE X(33) VALUE
               'KT S KONTO V SCHECK GESPERRT     '.
       01  KOPF3.
           02  FILLER          PICTURE X VALUE SPACE.
           02  FILLER          PICTURE X(33) VALUE
               'KONTO    NAME              SCHECK'.
           02  FILLER          PICTURE X(33) VALUE
               '    ART           BELEG          '.
           02  FILLER          PICTURE X(33) VALUE
               'BETRAG         SALDO       LIMIT '.
           02  FILLER          PICTURE X(33) VALUE
               ' UEBER LIMIT  W OFT  JA  NEIN    '.
       01  DRUCKZEILE.
           02  FILLER          PICTURE X VALUE SPACE.
           02  L-KONTO         PICTURE X(9).
           02  L-NAME          PICTURE X(18).
           02  L-SNR           PICTURE X(9).
           02  FILLER          PICTURE X VALUE SPACE.
           02  L-ART           PICTURE X(14).
           02  L-BELEG         PICTURE 9(8).
           02  L-BETRAG        PICTURE ZZ.ZZZ.ZZ9,99.
           02  L-SALDO         PICTURE ZZ.ZZZ.ZZ9,99-.
           02  L-LIMIT         PICTURE Z.ZZZ.ZZ9,99.
           02  L-UEBER         PICTURE ZZ.ZZZ.ZZ9,99.
           02  FILLER          PICTURE XX VALUE SPACES.
           02  L-WER           PICTURE X.
           02  L-FRUEHER       PICTURE ZZZ9.
           02  FILLER          PICTURE X(14) VALUE '  (  )  (  )'.
       01  SUMMEN-ZEILE.
           02  FILLER          PICTURE X VALUE SPACE.
           02  E-N             PICTURE ZZZ.ZZ9.
           02  FILLER          PICTURE X(49) VALUE ' POSTEN'.
           02  E-SUMME         PICTURE ZZZ.ZZZ.ZZ9,99.
           02  FILLER          PICTURE X(62) VALUE
               '     UNTERSCHRIFT ........................'.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT ZEILEN OUTPUT LISTE.
       LESEN.
           READ ZEILEN AT END GO TO SCHLUSS.
           IF Z-STELLE NOT = STELLE
               PERFORM ABSCHLUSS
               MOVE Z-STELLE TO STELLE
               PERFORM SEITE.
           IF AUF-SEITE GREATER 58 PERFORM SEITE.
           ADD 1 TO N N-ALLE.
           ADD Z-BETRAG TO SUMME.
           MOVE Z-KONTO TO L-KONTO.
           MOVE Z-NAME TO L-NAME.
           MOVE Z-SNR TO L-SNR.
           MOVE SPACES TO L-ART.
           IF Z-ART GREATER 0 AND Z-ART LESS 23
               MOVE ART-NAME (Z-ART) TO L-ART.
           MOVE Z-BELEG TO L-BELEG.
           MOVE Z-BETRAG TO L-BETRAG.
           MOVE Z-SALDO TO L-SALDO.
           MOVE Z-LIMIT TO L-LIMIT.
           MOVE Z-UEBER TO L-UEBER.
           MOVE Z-WER TO L-WER.
           MOVE Z-FRUEHER TO L-FRUEHER.
           WRITE LZEILE FROM DRUCKZEILE AFTER ADVANCING 1 LINES.
           ADD 1 TO AUF-SEITE.
           GO TO LESEN.
       SEITE.
           MOVE Z-TT TO H-TT.
           MOVE Z-MM TO H-MM.
           MOVE Z-JJ TO H-JJ.
           MOVE STELLE TO H-STELLE.
           IF STELLE = 0 MOVE 'ZAHLUNGSVERKEHR' TO H-WO
           ELSE MOVE 'GESCHAEFTSSTELLE' TO H-WO.
           WRITE LZEILE FROM KOPF1 AFTER ADVANCING NEUE-SEITE.
           WRITE LZEILE FROM KOPF2 AFTER ADVANCING 1 LINES.
           WRITE LZEILE FROM KOPF3 AFTER ADVANCING 2 LINES.
           MOVE SPACES TO LZEILE.
           WRITE LZEILE AFTER ADVANCING 1 LINES.
           MOVE 5 TO AUF-SEITE.
       ABSCHLUSS.
           IF N NOT = ZERO
               MOVE N TO E-N
               MOVE SUMME TO E-SUMME
               WRITE LZEILE FROM SUMMEN-ZEILE AFTER ADVANCING 2 LINES.
           MOVE ZERO TO N SUMME.
       SCHLUSS.
           PERFORM ABSCHLUSS.
           CLOSE ZEILEN LISTE.
           MOVE N-ALLE TO A-N.
           DISPLAY 'MORGENLISTE GEDRUCKT ' A-N.
           STOP RUN.
