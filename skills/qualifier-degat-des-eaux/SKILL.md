---
name: qualifier-degat-des-eaux
description: Qualifier une déclaration de dégât des eaux et préparer le dossier pour un gestionnaire.
---

1. Obtenir le numéro de contrat. S'il manque, le demander.
2. Appeler `get_contrat`. Si le contrat est introuvable, s'arrêter.
3. Appeler `pieces_manquantes` avec les pièces déjà fournies.
4. Appeler `chercher_clause` avec la situation décrite, exclusions comprises.
5. Présenter les articles cités et les pièces manquantes.

Ne jamais promettre un remboursement ni refuser un dossier : un gestionnaire décide.
