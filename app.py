
import os, json
from flask import Flask, render_template, request, redirect, url_for, jsonify
from vida import criar_exemplo, Pessoa

app = Flask(__name__)
DATA_PATH = os.path.join(os.path.dirname(__file__), 'data.json')

# Load or seed
if os.path.exists(DATA_PATH):
    try:
        with open(DATA_PATH, 'r', encoding='utf-8') as f:
            pessoa = Pessoa.from_dict(json.load(f))
    except Exception as e:
        print("Falha ao carregar JSON:", e)
        pessoa = criar_exemplo()
else:
    pessoa = criar_exemplo()

def save():
    try:
        with open(DATA_PATH, 'w', encoding='utf-8') as f:
            json.dump(pessoa.to_dict(), f, ensure_ascii=False, indent=2)
    except Exception as e:
        print('Erro ao salvar JSON:', e)

CONCEITO = (
    "Um objeto é uma abstração do mundo real que é formada a partir de uma classe "
    "que representa um molde que tem características (atributos) e comportamentos (métodos)."
)

CLASSES_INFO = [
    {"classe": "ProjetoDeNatureza", "atributos": ["proposito","valores","area_foco","metas"], "metodos": ["definir_meta(nome, valor)"]},
    {"classe": "EventoDeVida", "atributos": ["ano","descricao","tipo","fase","id"], "metodos": []},
    {"classe": "Pessoa", "atributos": ["nome (property)", "idade (property)", "projeto", "habilidades técnicas", "habilidades humanas", "eventos (lista)", "fase (string)", "papel (string)"], "metodos": ["crescer(anos)", "assumir(papel)", "aprender(habilidade, pontos)", "definir_habilidade(nome, valor)", "definir_habilidade_humana(nome, bool)", "add_evento(ano, tipo, descricao, fase)", "habilidades()", "habilidades_humanas()", "eventos()", "eventos_por_secao()", "to_dict()", "from_dict()"]},
    {"classe": "Fases (Infancia, Adolescencia, VidaAdulta)", "atributos": [], "metodos": ["rotina(pessoa)  # polimórfico"]},
    {"classe": "Papéis (Estudante, Desenvolvedor, GestorCondominio)", "atributos": [], "metodos": ["nome()", "executar(pessoa)  # polimórfico (strategy)"]},
]

@app.route("/", methods=["GET","POST"])
def index():
    if request.method == "POST":
        return redirect(url_for("index"))
    return render_template("index.html", pessoa=pessoa, conceito=CONCEITO, classes_info=CLASSES_INFO)

@app.route("/edit", methods=["GET","POST"])
def edit():
    global pessoa
    if request.method == "POST":
        action = request.form.get("action", "")

        if action == "update_profile":
            nome = request.form.get("nome","").strip()
            proposito = request.form.get("proposito","").strip()
            area_foco = request.form.get("area_foco","").strip()
            valores = request.form.get("valores","").split(",")
            pessoa.set_nome(nome)
            pessoa.set_projeto(proposito=proposito, area_foco=area_foco, valores_list=valores)
            save()
            return redirect(url_for("edit"))

        if action == "add_meta":
            m_nome = request.form.get("meta_nome","").strip()
            m_val = request.form.get("meta_valor","0").strip()
            try: m_val = int(m_val)
            except Exception: m_val = 0
            pessoa.set_meta(m_nome, m_val)
            save()
            return redirect(url_for("edit"))

        if action == "set_skill":
            h_nome = request.form.get("habilidade","").strip()
            h_val = request.form.get("habilidade_valor","0").strip()
            try: h_val = int(h_val)
            except Exception: h_val = 0
            pessoa.definir_habilidade(h_nome, h_val)
            save()
            return redirect(url_for("edit"))

        if action == "add_hab_humana":
            hh_nome = request.form.get("hab_humana_nome","").strip()
            hh_tem = request.form.get("hab_humana_tem")  # 'on' se marcado
            pessoa.definir_habilidade_humana(hh_nome, bool(hh_tem))
            save()
            return redirect(url_for("edit"))

        if action == "add_event":
            e_ano = request.form.get("ano","").strip()
            e_tipo = request.form.get("tipo","").strip()
            e_desc = request.form.get("descricao","").strip()
            e_fase = request.form.get("fase","").strip() or None
            pessoa.add_evento(e_ano, e_tipo, e_desc, fase=e_fase)
            save()
            return redirect(url_for("edit"))

        if action == "update_event":
            eid = request.form.get("event_id","").strip()
            desc = request.form.get("descricao","").strip()
            tipo = request.form.get("tipo","").strip()
            fase = request.form.get("fase","").strip() or None
            ev = pessoa.get_evento(eid)
            if ev:
                ev.descricao = desc
                ev.tipo = tipo
                ev.fase = fase
                save()
            return redirect(url_for("edit"))

        if action == "delete_event":
            eid = request.form.get("event_id","").strip()
            pessoa._eventos = [e for e in pessoa.eventos() if e.id != eid]
            save()
            return redirect(url_for("edit"))

        if action == "reset_seed":
            from vida import criar_exemplo
            pessoa = criar_exemplo()
            save()
            return redirect(url_for("edit"))

        return redirect(url_for("edit"))
    return render_template("edit.html", pessoa=pessoa)

@app.route("/reorder", methods=["POST"])
def reorder():
    # Recebe JSON: {"infancia": [ids], "adolescencia": [ids], "atual": [ids]}
    data = request.get_json(force=True, silent=True) or {}
    mapping = {"infancia": "Infância", "adolescencia": "Adolescência", "atual": "Momento Atual"}

    # Reconstroi a ordem e atualiza fase
    new_events = []
    for key in ("infancia","adolescencia","atual"):
        fase_label = mapping[key]
        for eid in data.get(key, []):
            ev = pessoa.get_evento(eid)
            if ev:
                ev.fase = fase_label
                new_events.append(ev)

    # Anexa os que não vieram (segurança)
    seen = {e.id for e in new_events}
    for e in pessoa.eventos():
        if e.id not in seen:
            new_events.append(e)

    pessoa._eventos = new_events
    save()
    return jsonify(ok=True)

@app.route("/health")
def health():
    return jsonify(status="ok"), 200

if __name__ == "__main__":
    app.run(debug=True)
