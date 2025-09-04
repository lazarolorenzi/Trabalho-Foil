
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from abc import ABC, abstractmethod
from uuid import uuid4

# ======= Componentes =======

@dataclass
class ProjetoDeNatureza:
    proposito: str
    valores: List[str] = field(default_factory=list)
    area_foco: str = "Indefinido"
    metas: Dict[str, int] = field(default_factory=dict)

    def definir_meta(self, nome: str, valor: int) -> None:
        self.metas[nome] = max(0, min(int(valor), 100))

# ======= Estratégia (Papel) =======

class Papel(ABC):
    @abstractmethod
    def nome(self) -> str: ...
    @abstractmethod
    def executar(self, p: "Pessoa") -> None: ...

class Estudante(Papel):
    def __init__(self, curso: str):
        self.curso = curso
    def nome(self) -> str: return f"Estudante ({self.curso})"
    def executar(self, p: "Pessoa") -> None:
        p.aprender("Aprendizado", 5)

class Desenvolvedor(Papel):
    def __init__(self, stack: str = "Python/JS"):
        self.stack = stack
    def nome(self) -> str: return f"Desenvolvedor ({self.stack})"
    def executar(self, p: "Pessoa") -> None:
        p.aprender("Programação", 8)
        p.aprender("Resolução de Problemas", 4)

class GestorCondominio(Papel):
    def nome(self) -> str: return "Gestor de Condomínios"
    def executar(self, p: "Pessoa") -> None:
        p.aprender("Gestão", 6)
        p.aprender("Comunicação", 4)

# ======= Fases (Polimorfismo) =======

class Fase(ABC):
    @abstractmethod
    def nome(self) -> str: ...
    @abstractmethod
    def rotina(self, p: "Pessoa") -> None: ...

class Infancia(Fase):
    def nome(self) -> str: return "Infância"
    def rotina(self, p: "Pessoa") -> None:
        p.aprender("Curiosidade", 3)

class Adolescencia(Fase):
    def nome(self) -> str: return "Adolescência"
    def rotina(self, p: "Pessoa") -> None:
        p.aprender("Autonomia", 3)

class VidaAdulta(Fase):
    def nome(self) -> str: return "Vida Adulta"
    def rotina(self, p: "Pessoa") -> None:
        p.aprender("Responsabilidade", 4)

# ======= Entidades =======

@dataclass
class EventoDeVida:
    ano: int
    descricao: str
    tipo: str
    fase: Optional[str] = None  # "Infância", "Adolescência", "Momento Atual"
    id: str = field(default_factory=lambda: uuid4().hex)

class Pessoa:
    __slots__ = ("__nome","__ano_nasc","__idade",
                 "_hab_tecnicas","_hab_humanas",
                 "_eventos","_fase","_papel","projeto")

    def __init__(self, nome: str, ano_nasc: int, projeto: ProjetoDeNatureza):
        self.__nome = nome
        self.__ano_nasc = ano_nasc
        self.__idade = 0
        self._hab_tecnicas: Dict[str,int] = {}
        self._hab_humanas: Dict[str,bool] = {}
        self._eventos: List[EventoDeVida] = []
        self._fase: Fase = Infancia()
        self._papel: Optional[Papel] = None
        self.projeto = projeto

    # Encapsulamento via properties
    @property
    def nome(self) -> str: return self.__nome
    @property
    def ano_nasc(self) -> int: return self.__ano_nasc
    @property
    def idade(self) -> int: return self.__idade
    @property
    def fase(self) -> str: return self._fase.nome()
    @property
    def papel(self) -> str: return self._papel.nome() if self._papel else "—"

    # Métodos de transformação
    def crescer(self, anos: int=1) -> None:
        self.__idade += anos
        self._atualizar_fase()

    def _atualizar_fase(self) -> None:
        if self.__idade < 12:
            self._fase = Infancia()
        elif self.__idade < 18:
            self._fase = Adolescencia()
        else:
            self._fase = VidaAdulta()

    def assumir(self, papel: Papel) -> None:
        self._papel = papel
        self._papel.executar(self)

    def aprender(self, habilidade: str, pontos: int) -> None:
        # técnica por padrão
        atual = self._hab_tecnicas.get(habilidade, 0)
        self._hab_tecnicas[habilidade] = min(atual + pontos, 100)

    def definir_habilidade(self, habilidade: str, valor: int) -> None:
        # técnica: 0..100
        self._hab_tecnicas[habilidade] = max(0, min(int(valor), 100))

    def definir_habilidade_humana(self, habilidade: str, possui: bool) -> None:
        # humana: bool (exibida como 0/100)
        if habilidade:
            self._hab_humanas[habilidade] = bool(possui)

    def set_nome(self, nome: str) -> None:
        if nome:
            self._Pessoa__nome = nome

    def set_projeto(self, proposito: str=None, area_foco: str=None, valores_list=None) -> None:
        if proposito is not None: self.projeto.proposito = proposito
        if area_foco is not None: self.projeto.area_foco = area_foco
        if valores_list is not None: self.projeto.valores = [v.strip() for v in valores_list if str(v).strip()]

    def set_meta(self, nome: str, valor: int) -> None:
        if nome: self.projeto.definir_meta(nome, valor)

    def add_evento(self, ano: Optional[int], tipo: str, descricao: str, fase: Optional[str] = None) -> None:
        try:
            ano_i = int(ano) if ano not in (None, "",) else 0
        except Exception:
            ano_i = 0
        if fase not in ("Infância","Adolescência","Momento Atual", None):
            fase = None
        self._eventos.append(EventoDeVida(ano_i, descricao or "", tipo or "outro", fase=fase))

    def viver_evento(self, evento: EventoDeVida) -> None:
        if isinstance(evento, EventoDeVida):
            self._eventos.append(evento)

    # Dados para exibir e manipular
    def habilidades(self) -> Dict[str,int]:  # técnicas
        return dict(sorted(self._hab_tecnicas.items()))
    def habilidades_humanas(self) -> Dict[str,bool]:
        return dict(sorted(self._hab_humanas.items()))
    def eventos(self) -> List[EventoDeVida]:
        return list(self._eventos)
    def get_evento(self, eid: str) -> Optional[EventoDeVida]:
        for e in self._eventos:
            if e.id == eid:
                return e
        return None
    def eventos_por_secao(self):
        corte_inf = self.__ano_nasc + 12
        corte_ado = self.__ano_nasc + 18
        secs = {"Infância": [], "Adolescência": [], "Momento Atual": []}
        for e in self._eventos:
            # prioridade: seção explícita
            if e.fase in secs:
                secs[e.fase].append(e); continue
            # fallback por ano
            if e.ano < corte_inf:
                secs["Infância"].append(e)
            elif e.ano < corte_ado:
                secs["Adolescência"].append(e)
            else:
                secs["Momento Atual"].append(e)
        return secs

    # ------- Persistência JSON -------
    def to_dict(self) -> dict:
        papel_dict = None
        if self._papel:
            t = type(self._papel).__name__
            if t == "Estudante":
                papel_dict = {"type": t, "curso": getattr(self._papel, "curso", "")}
            elif t == "Desenvolvedor":
                papel_dict = {"type": t, "stack": getattr(self._papel, "stack", "")}
            else:
                papel_dict = {"type": t}
        return {
            "nome": self.__nome,
            "ano_nasc": self.__ano_nasc,
            "idade": self.__idade,
            "projeto": {
                "proposito": self.projeto.proposito,
                "valores": list(self.projeto.valores),
                "area_foco": self.projeto.area_foco,
                "metas": dict(self.projeto.metas),
            },
            "habilidades_tecnicas": dict(self._hab_tecnicas),
            "habilidades_humanas": {k: bool(v) for k, v in self._hab_humanas.items()},
            "eventos": [{
                "ano": e.ano, "descricao": e.descricao, "tipo": e.tipo,
                "fase": e.fase, "id": e.id
            } for e in self._eventos],
            "papel": papel_dict,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Pessoa":
        projeto_dict = data.get("projeto", {})
        projeto = ProjetoDeNatureza(
            proposito=projeto_dict.get("proposito",""),
            valores=list(projeto_dict.get("valores", [])),
            area_foco=projeto_dict.get("area_foco","Indefinido"),
            metas=dict(projeto_dict.get("metas", {})),
        )
        p = Pessoa(data.get("nome","Sem Nome"), int(data.get("ano_nasc", 2000)), projeto)
        # Idade: aplicar crescer para atualizar fase corretamente
        idade = int(data.get("idade", 0))
        if idade > 0:
            p.crescer(idade)

        # Habilidades
        for k, v in dict(data.get("habilidades_tecnicas", {})).items():
            p.definir_habilidade(k, int(v))
        for k, v in dict(data.get("habilidades_humanas", {})).items():
            p.definir_habilidade_humana(k, bool(v))

        # Eventos (preservando id e fase)
        for ev in list(data.get("eventos", [])):
            e = EventoDeVida(
                ano=int(ev.get("ano", 0)),
                descricao=ev.get("descricao",""),
                tipo=ev.get("tipo","outro"),
                fase=ev.get("fase", None),
                id=ev.get("id", None) or uuid4().hex,
            )
            p.viver_evento(e)

        # Papel (sem executar para não alterar habilidades)
        papel = data.get("papel", None)
        if isinstance(papel, dict):
            t = papel.get("type")
            if t == "Estudante":
                p._papel = Estudante(papel.get("curso",""))
            elif t == "Desenvolvedor":
                p._papel = Desenvolvedor(papel.get("stack","Python/JS"))
            elif t == "GestorCondominio":
                p._papel = GestorCondominio()
            else:
                p._papel = None
        return p

# ======= Seed atualizado =======

def criar_exemplo() -> Pessoa:
    projeto = ProjetoDeNatureza(
        proposito="Aplicar tecnologia para educação e comunidade.",
        valores=["curiosidade","cooperação","persistência"],
        area_foco="IA + Ciência de Dados",
    )
    projeto.definir_meta("graduação SI", 90)  # atualmente 90%
    projeto.definir_meta("estágio em ciência de dados (IA)", 0)

    p = Pessoa("Lázaro Vissoto Lorenzi", 2001, projeto)

    # Idade simulada e papel inicial
    p.crescer(20)
    p._papel = Desenvolvedor("Python/JS + Data Science")  # set direto (não altera habilidades)

    # Habilidades técnicas fixadas
    p.definir_habilidade("Programação", 80)
    p.definir_habilidade("Resolução de Problemas", 60)

    return p
