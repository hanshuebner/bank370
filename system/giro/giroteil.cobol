       IDENTIFICATION DIVISION.
       PROGRAM-ID. GIROTEIL.
       REMARKS. ERSTER SCHRITT DES ABENDS. JEDER AUFTRAG KOMMT EINMAL
                ZU DEM KONTO, DAS UEBER IHN ENTSCHEIDET: ZUM
                BELASTETEN, SONST ZUM EMPFAENGER. STUFE 1 GELD VON
                AUSSEN, 2 WAS BEZAHLT WERDEN MUSS, 3 ALLES ANDERE.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT AUFTRAG ASSIGN TO UT-S-AUFTRAG.
           SELECT TEIL    ASSIGN TO UT-S-TEIL.
       DATA DIVISION.
       FILE SECTION.
       FD  AUFTRAG LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS ASATZ.
       01  ASATZ.
           02  A-BELEG         PICTURE 9(8).
           02  A-ART           PICTURE XX.
           02  A-SOLL          PICTURE X(8).
           02  A-HABEN         PICTURE X(8).
           02  A-BETRAG        PICTURE 9(9)V99.
           02  A-MUSS          PICTURE X.
           02  A-SNR           PICTURE X(8).
           02  FILLER          PICTURE X(34).
       FD  TEIL    LABEL RECORDS ARE STANDARD BLOCK CONTAINS 0 RECORDS
           RECORDING MODE IS F  DATA RECORD IS TSATZ.
       01  TSATZ.
           02  T-KONTO         PICTURE X(8).
           02  T-STUFE         PICTURE X.
           02  T-BELEG         PICTURE 9(8).
           02  T-ART           PICTURE XX.
           02  T-GEGEN         PICTURE X(8).
           02  T-BETRAG        PICTURE 9(9)V99.
           02  T-FREI          PICTURE X.
           02  T-SNR           PICTURE X(8).
           02  FILLER          PICTURE X(33).
       WORKING-STORAGE SECTION.
       77  N                   PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  N-UEBER             PICTURE S9(7) COMPUTATIONAL-3 VALUE 0.
       77  SUMME               PICTURE S9(13)V99 COMPUTATIONAL-3
                               VALUE 0.
       PROCEDURE DIVISION.
       ANFANG.
           OPEN INPUT AUFTRAG OUTPUT TEIL.
       LESEN.
           READ AUFTRAG AT END GO TO SCHLUSS.
           ADD 1 TO N.
           ADD A-BETRAG TO SUMME.
           MOVE SPACES TO TSATZ.
           MOVE A-BELEG TO T-BELEG.
           MOVE A-ART TO T-ART.
           MOVE A-BETRAG TO T-BETRAG.
           MOVE A-SNR TO T-SNR.
      *    F: EINZELN FREIGEGEBEN, GEHT TROTZ SPERRE. FORDERUNGEN DER
      *    BANK SELBST AUCH: RATE, RUECKSCHECK, SCHECKGEBUEHR
           IF A-MUSS = 'F' OR A-ART = '17' OR A-ART = '20'
                   OR A-ART = '22'
               MOVE 'F' TO T-FREI.
           IF A-SOLL = SPACES
               MOVE A-HABEN TO T-KONTO
               MOVE '1' TO T-STUFE
           ELSE
               MOVE A-SOLL TO T-KONTO
               MOVE A-HABEN TO T-GEGEN
               MOVE '3' TO T-STUFE
               IF A-MUSS = 'J' OR T-FREI = 'F' MOVE '2' TO T-STUFE
      *    GARANTIERT IST EIN EC-SCHECK NUR BIS 300 DM, WAS AUCH IMMER
      *    AUF DEM BELEG STEHT (ENTSCHEIDUNG 64)
                   IF A-ART = '11' AND A-BETRAG GREATER 300
                       MOVE '3' TO T-STUFE
                       ADD 1 TO N-UEBER.
           WRITE TSATZ.
           GO TO LESEN.
       SCHLUSS.
           CLOSE AUFTRAG TEIL.
           DISPLAY 'AUFTRAEGE ' N ' SUMME ' SUMME.
           DISPLAY 'EC-SCHECKS UEBER 300 DM ' N-UEBER.
           STOP RUN.
