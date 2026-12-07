# calculatrice.py - Programme interactif
print("=== CALCULATRICE SIMPLE ===\n")

# Demander deux nombres
nombre1 = input("Entrez le premier nombre : ")
nombre2 = input("Entrez le deuxième nombre : ")

# Convertir en nombres (input retourne du texte)
n1 = int(nombre1)
n2 = int(nombre2)

# Calculs
somme = n1 + n2
difference = n1 - n2
produit = n1 * n2

# Affichage
print(f"\n=== RÉSULTATS ===")
print(f"{n1} + {n2} = {somme}")
print(f"{n1} - {n2} = {difference}")
print(f"{n1} × {n2} = {produit}")

# Bonus : division (si diviseur non nul)
if n2 != 0:
    division = n1 / n2
    print(f"{n1} ÷ {n2} = {division}")
else:
    print("Division par zéro impossible.")
