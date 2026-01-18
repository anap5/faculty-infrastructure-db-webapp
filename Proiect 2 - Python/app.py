from flask import (
    Flask, jsonify, request, abort,
    render_template, redirect, url_for, flash
)
import os
import db

app = Flask(__name__) #creeare aplicatiei unde este codul
    #Flask(...) este constructorul aplicatiei web 
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev") #pentru functionarea flash messages 


#API JSON:
@app.post("/adaugaCladire") #=cand cineva face un request de tip POST la URL-ul /adaugaCladire
def api_adaugaCladire():
    data = request.get_json(silent=True) or {}

    #etrag campurile din JSON
    nume = data.get("nume")
    idfacultate = data.get("idfacultate")
    idlocatie = data.get("idlocatie")

    if not nume or idfacultate is None or idlocatie is None:
        return jsonify({"error": "Campuri obligatorii: nume, idfacultate, idlocatie"}), 400  #400 Bad Request (Clien error)

    try:
        new_id = db.adaugaCladire(nume, idfacultate, idlocatie) 
            #in new_id o sa fie id-ul returnat de functia adaugaCladire din fisierul db.py, respectiv id-ul cladirii adaugate 
        return jsonify({"message": "OK", "idcladire": new_id}), 201  #201 Created
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500 #500 Internal Server Error 


@app.post("/adaugaFacultate")
def api_adaugaFacultate():
    data = request.get_json(silent=True) or {}
    nume = data.get("nume")
    universitate = data.get("universitate")
    telefon = data.get("telefon")

    if not nume or not universitate or not telefon:
        return jsonify({"error": "Campuri obligatorii: nume, universitate, telefon"}), 400

    try:
        new_id = db.adaugaFacultate(nume, universitate, telefon)
        return jsonify({"message": "OK", "idfacultate": new_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.post("/adaugaLocatie")
def api_adaugaLocatie():
    data = request.get_json(silent=True) or {}
    oras = data.get("oras")
    strada = data.get("strada")
    numar = data.get("numar")

    if not oras or not strada or not numar:
        return jsonify({"error": "Campuri obligatorii: oras, strada, numar"}), 400

    try:
        new_id = db.adaugaLocatie(oras, strada, numar)
        return jsonify({"message": "OK", "idlocatie": new_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


#UI HTML:
@app.get("/")
def index():
    return render_template("index.html") 
           #cauta fisierul "index.html" si il "renderizeaza", respectiv il pregateste si il trimite ca raspuns catre browser
           #browserul il afiseaza ca pagina

@app.get("/ui/cladiri")
def ui_cladiri_list():
    rows = db.vedeCladiri()  #ia datele din baza de date si returneaza dictionarul
    return render_template("tabela_cladiri.html", cladiri=rows)
                                                #cladiri este o variabila care contine lista rows
                                                #cu aceasta variabila vom afisa randurile (in HTML)

@app.get("/ui/facultati")
def ui_facultati_list():
    rows = db.vedeTabela("facultati")
    return render_template("tabela_facultati.html", facultati=rows)


@app.get("/ui/locatii")
def ui_locatii_list():
    rows = db.vedeTabela("locatii")
    return render_template("tabela_locatii.html", locatii=rows)


#UI CRUD:
#DELETE UI:
@app.post("/ui/cladiri/delete")
def ui_cladiri_delete():
    keys = request.form.getlist("primarykey")  #id-ul primit din checkpoint

    if not keys:
        flash("Nu ai selectat nicio clădire pentru ștergere.")
        return redirect(url_for("ui_cladiri_list")) #intoarcere la lista cu cladiri

    db.stergeDateTabela(keys, "cladiri", "idcladire")
    return render_template("sterge_cladire_ok.html")


@app.post("/ui/facultati/delete")
def ui_facultati_delete():
    keys = request.form.getlist("primarykey")
    if not keys:
        flash("Nu ai selectat nicio facultate pentru ștergere.")
        return redirect(url_for("ui_facultati_list"))

    db.stergeDateTabela(keys, "facultati", "idfacultate")
    return render_template("sterge_facultate_ok.html")


@app.post("/ui/locatii/delete")
def ui_locatii_delete():
    keys = request.form.getlist("primarykey")
    if not keys:
        flash("Nu ai selectat nicio locație pentru ștergere.")
        return redirect(url_for("ui_locatii_list"))

    db.stergeDateTabela(keys, "locatii", "idlocatie")
    return render_template("sterge_locatie_ok.html")


#NEW UI:
@app.get("/ui/cladiri/new")
def ui_cladiri_new_form():
    facultati = db.vedeTabela("facultati") #am dropdown pt Facultate
    locatii = db.vedeTabela("locatii")    #am dropdown pt Locatie
    return render_template("nou_cladire.html", facultati=facultati, locatii=locatii)


@app.post("/ui/cladiri/new")
def ui_cladiri_new_post():
    #citire campuri din formulare:
    idF = request.form.get("idfacultate", type=int)
    idL = request.form.get("idlocatie", type=int)
    nume = (request.form.get("nume") or "").strip() 
            #.strip() elimina spatiile libere de la capete

    if not idF or not idL or not nume:
        flash("Completează toate câmpurile (facultate, locație, nume).")
        return redirect(url_for("ui_cladiri_new_form"))

    db.adaugaCladire(nume, idF, idL)
    return render_template("nou_cladire_ok.html")


@app.get("/ui/facultati/new")
def ui_facultati_new_form():
    return render_template("nou_facultate.html")


@app.post("/ui/facultati/new")
def ui_facultati_new_post():
    nume = (request.form.get("nume") or "").strip()
    universitate = (request.form.get("universitate") or "").strip()
    telefon = (request.form.get("telefon") or "").strip()

    if not nume or not universitate or not telefon:
        flash("Completează toate câmpurile (nume, universitate, telefon).")
        return redirect(url_for("ui_facultati_new_form"))

    db.adaugaFacultate(nume, universitate, telefon)
    return render_template("nou_facultate_ok.html")


@app.get("/ui/locatii/new")
def ui_locatii_new_form():
    return render_template("nou_locatie.html")


@app.post("/ui/locatii/new")
def ui_locatii_new_post():
    oras = (request.form.get("oras") or "").strip()
    strada = (request.form.get("strada") or "").strip()
    numar = (request.form.get("numar") or "").strip()

    if not oras or not strada or not numar:
        flash("Completează toate câmpurile (oraș, stradă, număr).")
        return redirect(url_for("ui_locatii_new_form"))

    db.adaugaLocatie(oras, strada, numar)
    return render_template("nou_locatie_ok.html")


#EDIT UI:
#cladiri:
@app.get("/ui/cladiri/edit")
def ui_cladiri_edit_pick():
    cladiri = db.vedeCladiri()
    return render_template("modifica_cladire_select.html", cladiri=cladiri)


@app.post("/ui/cladiri/edit/form")
def ui_cladiri_edit_form():
    keys = request.form.getlist("primarykey")

    if not keys:
        flash("Selectează o clădire pentru modificare.")
        return redirect(url_for("ui_cladiri_edit_pick"))
    
    if len(keys) != 1: #daca a fost selectata mai mult de o cladire
        flash("Selectează exact o singură clădire.")
        return redirect(url_for("ui_cladiri_edit_pick"))

    idc = int(keys[0]) #transforma keys care e un string in int
    rows = db.intoarceCladireId(idc)
    if not rows:
        flash("Clădirea selectată nu există.")
        return redirect(url_for("ui_cladiri_edit_pick"))

    cladire = rows[0] #rows este o lista doar cu un eleent iar rows[0] este elementul respectiv
    facultati = db.vedeTabela("facultati")
    locatii = db.vedeTabela("locatii")
    return render_template("m1_cladire.html", cladire=cladire, facultati=facultati, locatii=locatii)


@app.post("/ui/cladiri/edit/save")
def ui_cladiri_edit_save():
    idcladire = request.form.get("idcladire", type=int)
    nume = (request.form.get("nume") or "").strip()
    idfacultate = request.form.get("idfacultate", type=int)
    idlocatie = request.form.get("idlocatie", type=int)

    if not idcladire or not nume or not idfacultate or not idlocatie:
        flash("Completează toate câmpurile.")
        return redirect(url_for("ui_cladiri_edit_pick"))

    db.modificaTabela(
        "cladiri", "idcladire", idcladire,
        ["nume", "idfacultate", "idlocatie"],
        [nume, idfacultate, idlocatie],
    )
    return render_template("modifica_cladire_ok.html")


#facultati:
@app.get("/ui/facultati/edit")
def ui_facultati_edit_pick():
    facultati = db.vedeTabela("facultati")
    return render_template("modifica_facultate_select.html", facultati=facultati)


@app.post("/ui/facultati/edit/form")
def ui_facultati_edit_form():
    keys = request.form.getlist("primarykey")
    if not keys:
        flash("Selectează o facultate pentru modificare.")
        return redirect(url_for("ui_facultati_edit_pick"))
    if len(keys) != 1:
        flash("Selectează exact o singură facultate.")
        return redirect(url_for("ui_facultati_edit_pick"))

    idf = int(keys[0])
    rows = db.intoarceLinieDupaId("facultati", "idfacultate", idf)
    if not rows:
        flash("Facultatea selectată nu există.")
        return redirect(url_for("ui_facultati_edit_pick"))

    return render_template("m1_facultate.html", facultate=rows[0])


@app.post("/ui/facultati/edit/save")
def ui_facultati_edit_save():
    idfacultate = request.form.get("idfacultate", type=int)
    nume = (request.form.get("nume") or "").strip()
    universitate = (request.form.get("universitate") or "").strip()
    telefon = (request.form.get("telefon") or "").strip()

    if not idfacultate or not nume or not universitate or not telefon:
        flash("Completează toate câmpurile.")
        return redirect(url_for("ui_facultati_edit_pick"))

    db.modificaTabela(
        "facultati", "idfacultate", idfacultate,
        ["nume", "universitate", "telefon"],
        [nume, universitate, telefon],
    )
    return render_template("modifica_facultate_ok.html")


#locatii:
@app.get("/ui/locatii/edit")
def ui_locatii_edit_pick():
    locatii = db.vedeTabela("locatii")
    return render_template("modifica_locatie_select.html", locatii=locatii)


@app.post("/ui/locatii/edit/form")
def ui_locatii_edit_form():
    keys = request.form.getlist("primarykey")
    if not keys:
        flash("Selectează o locație pentru modificare.")
        return redirect(url_for("ui_locatii_edit_pick"))
    if len(keys) != 1:
        flash("Selectează exact o singură locație.")
        return redirect(url_for("ui_locatii_edit_pick"))

    idl = int(keys[0])
    rows = db.intoarceLinieDupaId("locatii", "idlocatie", idl)
    if not rows:
        flash("Locația selectată nu există.")
        return redirect(url_for("ui_locatii_edit_pick"))

    return render_template("m1_locatie.html", locatie=rows[0])


@app.post("/ui/locatii/edit/save")
def ui_locatii_edit_save():
    idlocatie = request.form.get("idlocatie", type=int)
    oras = (request.form.get("oras") or "").strip()
    strada = (request.form.get("strada") or "").strip()
    numar = (request.form.get("numar") or "").strip()

    if not idlocatie or not oras or not strada or not numar:
        flash("Completează toate câmpurile.")
        return redirect(url_for("ui_locatii_edit_pick"))

    db.modificaTabela(
        "locatii", "idlocatie", idlocatie,
        ["oras", "strada", "numar"],
        [oras, strada, numar],
    )
    return render_template("modifica_locatie_ok.html")


if __name__ == "__main__":
    app.run(debug=True)
