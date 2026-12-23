       IDENTIFICATION DIVISION.
       PROGRAM-ID. GIROAEND.
       REMARKS. AENDERUNGEN AM STAMM, VOR DEM ABENDLAUF. KARTEN NACH
                KONTO SORTIERT. N = NEUES KONTO, L = LIMIT, A = NAME,
                G = AUFLOESEN (NUR BEI SALDO NULL). WAS NICHT PASST,
                WIRD ABGELEHNT UND AENDERT NICHTS.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       SPECIAL-NAMES.
           DECIMAL-POINT IS COMMA.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT DATUMK  ASSIGN TO UT-S-DATUMK.
           SELECT KARTEN  ASSIGN TO UT-S-KARTEN.
       DATA DIVISION.
       FILE SECTION.
       FD  DATUMK  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS DKARTE.
       01  DKARTE.
           02  D-TT            PICTURE 99.
           02  D-MM            PICTURE 99.
           02  D-JJ            PICTURE 99.
           02  V-TT            PICTURE 99.
           02  V-MM            PICTURE 99.
           02  V-JJ            PICTURE 99.
           02  FILLER          PICTURE X(68).
       FD  KARTEN  LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS C.
       01  C.
           02  C-NUMMER        PICTURE X(8).
           02  C-WAS           PICTURE X.
           02  C-STELLE        PICTURE 99.
           02  C-ART           PICTURE X.
           02  C-NAME          PICTURE X(30).
           02  C-LIMIT         PICTURE 9(9)V99.
           02  FILLER          PICTURE X(27).
       WORKING-STORAGE SECTION.
      *    LETZTER ABEND, DER IM STAMM STEHT. MUSS DER VORIGE SEIN: EIN
      *    ABEND DARF WEDER FEHLEN NOCH ZWEIMAL GEBUCHT WERDEN
       77  LETZTER             PICTURE X(6) VALUE SPACES.
       77  WAS                 PICTURE X(8).
       77  ZUSTAND             PICTURE 9 VALUE 0.
       77  HEUTE               PICTURE S9(5) COMPUTATIONAL-3.
       77  VORIGE              PICTURE X(8) VALUE LOW-VALUES.
       77  STAMM-ENDE          PICTURE X VALUE 'N'.
       77  GRUND               PICTURE X(24).
       77  N-KARTEN            PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-FALSCH            PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-NEU               PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-WEG               PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-LIMIT             PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-KONTEN            PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  A-N                 PICTURE ZZZ.ZZ9.
       01  ALTES-KONTO         PICTURE X(120).
       01  VORHER.
           02  VO-JJ           PICTURE 99.
           02  VO-MM           PICTURE 99.
           02  VO-TT           PICTURE 99.
           COPY GIROKTO.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT DATUMK KARTEN.
           READ DATUMK AT END DISPLAY '*** DATUM FEHLT'
               MOVE 16 TO RETURN-CODE
               STOP RUN.
           COMPUTE HEUTE = D-JJ * 360 + (D-MM - 1) * 30 + D-TT.
           IF D-TT = 31 SUBTRACT 1 FROM HEUTE.
           MOVE V-TT TO VO-TT.
           MOVE V-MM TO VO-MM.
           MOVE V-JJ TO VO-JJ.
           MOVE 'AUF' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           PERFORM STAMM-LESEN.
       KARTE.
           READ KARTEN AT END GO TO REST.
           ADD 1 TO N-KARTEN.
           IF C-NUMMER LESS VORIGE
               MOVE 'FALSCHE REIHENFOLGE' TO GRUND
               PERFORM ABLEHNEN
               GO TO KARTE.
           MOVE C-NUMMER TO VORIGE.
       VERGLEICHEN.
           IF STAMM-ENDE = 'N' AND K-NUMMER LESS C-NUMMER
               PERFORM STAMM-SCHREIBEN
               PERFORM STAMM-LESEN
               GO TO VERGLEICHEN.
           IF STAMM-ENDE = 'N' AND K-NUMMER = C-NUMMER GO TO VORHANDEN.
           IF C-WAS NOT = 'N'
               MOVE 'KONTO GIBT ES NICHT' TO GRUND
               PERFORM ABLEHNEN
               GO TO KARTE.
           IF C-ART NOT = 'P' AND C-ART NOT = 'B'
               MOVE 'ART FEHLT' TO GRUND
               PERFORM ABLEHNEN
               GO TO KARTE.
      *    DAS GELESENE KONTO WARTET, DAS NEUE KOMMT DAVOR
           MOVE KONTO TO ALTES-KONTO.
           MOVE SPACES TO KONTO.
           MOVE C-NUMMER TO K-NUMMER.
           MOVE C-STELLE TO K-STELLE.
           MOVE C-ART TO K-ART.
           MOVE 'O' TO K-STATUS.
           MOVE C-NAME TO K-NAME.
           MOVE C-LIMIT TO K-LIMIT.
           MOVE ZERO TO K-SALDO K-HABENZAHL K-SOLLZAHL K-AUSZUG
               K-POSTEN.
           MOVE HEUTE TO K-TAG.
           ADD 1 TO N-NEU.
           PERFORM STAMM-SCHREIBEN.
           MOVE ALTES-KONTO TO KONTO.
           GO TO KARTE.
       VORHANDEN.
           IF K-STATUS = 'G' AND C-WAS NOT = 'N'
               MOVE 'KONTO IST AUFGELOEST' TO GRUND
               PERFORM ABLEHNEN
               GO TO KARTE.
           IF C-WAS = 'L'
               MOVE C-LIMIT TO K-LIMIT
               ADD 1 TO N-LIMIT
               GO TO KARTE.
           IF C-WAS = 'A'
               MOVE C-NAME TO K-NAME
               GO TO KARTE.
      *    S: HEUTE WIRD DER REST AUSGEZAHLT, GIROBUCH SCHLIESST DANN
           IF C-WAS = 'S'
               MOVE 'S' TO K-STATUS
               ADD 1 TO N-WEG
               GO TO KARTE.
           IF C-WAS = 'G' AND K-SALDO = ZERO
               MOVE 'G' TO K-STATUS
               MOVE ZERO TO K-LIMIT
               ADD 1 TO N-WEG
               GO TO KARTE.
           MOVE 'KARTENART UNBEKANNT' TO GRUND.
           IF C-WAS = 'N' MOVE 'KONTO GIBT ES SCHON' TO GRUND.
           IF C-WAS = 'G' MOVE 'SALDO IST NICHT NULL' TO GRUND.
           PERFORM ABLEHNEN.
           GO TO KARTE.
       ABLEHNEN.
           ADD 1 TO N-FALSCH.
           DISPLAY 'ABGELEHNT ' C-NUMMER ' ' C-WAS ' ' GRUND.
       STAMM-LESEN.
           MOVE 'LIES' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           IF ZUSTAND = 1 MOVE 'J' TO STAMM-ENDE.
           IF ZUSTAND = 0 AND K-BUCHTAG GREATER LETZTER
               MOVE K-BUCHTAG TO LETZTER.
       STAMM-SCHREIBEN.
           ADD 1 TO N-KONTEN.
           MOVE 'SCHREIB' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
       REST.
           IF STAMM-ENDE = 'N'
               PERFORM STAMM-SCHREIBEN
               PERFORM STAMM-LESEN
               GO TO REST.
           MOVE 'ZU' TO WAS.
           CALL 'GIRODAT' USING WAS KONTO ZUSTAND.
           CLOSE DATUMK KARTEN.
           MOVE N-KARTEN TO A-N.
           DISPLAY 'KARTEN           ' A-N.
           MOVE N-FALSCH TO A-N.
           DISPLAY 'ABGELEHNT        ' A-N.
           MOVE N-NEU TO A-N.
           DISPLAY 'NEUE KONTEN      ' A-N.
           MOVE N-WEG TO A-N.
           DISPLAY 'AUFGELOEST       ' A-N.
           MOVE N-LIMIT TO A-N.
           DISPLAY 'LIMITE GEAENDERT ' A-N.
           MOVE N-KONTEN TO A-N.
           DISPLAY 'KONTEN IM STAMM  ' A-N.
           IF LETZTER NOT = SPACES AND LETZTER NOT = VORHER
               DISPLAY '*** DER STAMM STEHT AUF DEM ABEND ' LETZTER
                   ', ERWARTET ' VORHER
               MOVE 16 TO RETURN-CODE.
           STOP RUN.
