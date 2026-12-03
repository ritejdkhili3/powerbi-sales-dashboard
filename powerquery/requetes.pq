// =====================================================================
//  Power Query (M) — une requête par table.
//  1) Accueil > Nouvelle source > Requête vide > Éditeur avancé > coller une requête.
//  2) Créer d'abord le paramètre « DossierDonnees » (Gérer les paramètres > Nouveau, type Texte)
//     avec le chemin du dossier data, par exemple : C:\Users\ASUS\powerbi-maisonplus\data\
// =====================================================================

// ---------- fait_ventes ----------------------------------------------
let
    Source = Csv.Document(File.Contents(DossierDonnees & "fait_ventes.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {
        {"id_commande", type text}, {"date", type date}, {"id_magasin", type text}, {"id_produit", type text},
        {"id_client", type text}, {"canal", type text}, {"quantite", Int64.Type}, {"taux_remise", type number},
        {"prix_unitaire", Currency.Type}, {"montant_ht", Currency.Type}, {"cout_total", Currency.Type}, {"est_retourne", Int64.Type}
    }, "en-US")
in
    Types

// ---------- dim_date ---------------------------------------------------
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_date.csv"), [Delimiter = ",", Encoding = 65001]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {
        {"date", type date}, {"annee", Int64.Type}, {"trimestre", type text}, {"num_mois", Int64.Type}, {"mois", type text},
        {"annee_mois", type text}, {"jour_semaine", type text}, {"num_jour_semaine", Int64.Type}, {"est_weekend", type logical}
    }, "en-US")
in
    Types

// ---------- dim_produit ------------------------------------------------
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_produit.csv"), [Delimiter = ",", Encoding = 65001]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {
        {"id_produit", type text}, {"produit", type text}, {"categorie", type text},
        {"prix_catalogue", Currency.Type}, {"cout_unitaire", Currency.Type}
    }, "en-US")
in
    Types

// ---------- dim_magasin ------------------------------------------------
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_magasin.csv"), [Delimiter = ",", Encoding = 65001]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {
        {"id_magasin", type text}, {"magasin", type text}, {"region", type text}, {"format", type text}, {"annee_ouverture", Int64.Type}
    }, "en-US"),
    // Catégorie de données « Ville » pour la carte : Outils de colonne > Catégorie de données
    AjoutPays = Table.AddColumn(Types, "pays", each "France", type text)
in
    AjoutPays

// ---------- dim_client -------------------------------------------------
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_client.csv"), [Delimiter = ",", Encoding = 65001]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"id_client", type text}, {"segment", type text}, {"tranche_age", type text}})
in
    Types

// ---------- objectifs --------------------------------------------------
let
    Source = Csv.Document(File.Contents(DossierDonnees & "objectifs.csv"), [Delimiter = ",", Encoding = 65001]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"id_magasin", type text}, {"date_mois", type date}, {"objectif_ca", Currency.Type}}, "en-US")
in
    Types
