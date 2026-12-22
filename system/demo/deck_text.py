"""Text and amounts as our card decks need them."""
KIND = dict(GP='PRIVATGIRO', GB='GESCH.GIRO', SP='SPARKONTO', TD='FESTGELD', PL='PRIVATDARL.', BL='GESCH.DARL.', ML='HYPOTHEK')
def text(s, n):
    s = s.replace('ß', 'ss').upper()
    for a, b in (('Ä', 'AE'), ('Ö', 'OE'), ('Ü', 'UE')): s = s.replace(a, b)
    return s.encode('ascii', 'replace').decode()[:n].ljust(n)
def punch(b):
    """Eleven digits; a minus is punched over the last one, as COBOL expects it."""
    d = f'{abs(b):011d}'
    return d[:10] + '}JKLMNOPQR'[int(d[10])] if b < 0 else d
