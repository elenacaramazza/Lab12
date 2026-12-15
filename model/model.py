import copy

import networkx as nx
from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G=nx.Graph()
        self.lista_magazzini=DAO.get_all_magazzini()
        self._dizionario_magazzini={m.id: m for m in self.lista_magazzini}
        self._fattori_strada={"autostrada":	1.0,"statale":1.5, "sterrata":2.0}

        self._pesoMigliore = float("inf")
        self._soluzioneMigliore = []


    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        self.G.clear()
        lista_rotte = DAO.get_rotte_by_year(year)
        for rotta in lista_rotte:
            m1=self._dizionario_magazzini[rotta.id_magazzino1]
            m2 = self._dizionario_magazzini[rotta.id_magazzino2]
            fattore_strada=self._fattori_strada[rotta.tipo_strada]
            peso=float(rotta.distanza) * float(fattore_strada)
            self.G.add_edge(m1,m2,weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        pesi=[]
        for arco in self.G.edges(data=True):
            peso=arco[2]["weight"]
            pesi.append(peso)
        return min(pesi),max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori=0
        maggiori=0
        for arco in self.G.edges(data=True):
            peso=arco[2]["weight"]
            if peso < soglia:
                minori+=1
            if peso > soglia:
                maggiori+=1
        return minori,maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO

    def calcola_cammino_minimo(self,soglia):
        #Creo un grafo temporaneo solo con gli archi che hanno weight > soglia
        grafo_filtrato=nx.Graph()
        for arco in self.G.edges(data=True):
            u=arco[0]
            v=arco[1]
            peso=arco[2]["weight"]
            if peso>soglia:
                grafo_filtrato.add_edge(u,v,weight=peso)

        peso_migliore=float("inf")
        percorso_migliore=[]

        for partenza in grafo_filtrato.nodes():
            #single_source_dijkstra restituisce un tupla di due dizionari
            costi,percorsi=nx.single_source_dijkstra(grafo_filtrato, partenza, weight="weight")
            for arrivo in percorsi:
                percorso = percorsi[arrivo]
                costo = costi[arrivo]
                # Vincolo: almeno 2 archi (quindi almeno 3 nodi)
                if len(percorso) >= 3 and costo < peso_migliore:
                    peso_migliore = costo
                    percorso_migliore = percorso

        if len(percorso_migliore) == 0:
             return 0, []

        return peso_migliore, percorso_migliore

    def calcola_cammino_minimo_ricorsione(self, soglia):

        # Provo a far partire il cammino da ogni nodo del grafo
        for partenza in self.G.nodes():
            parziale = [partenza]
            self.ricorsione(parziale, soglia)

        if len(self._soluzioneMigliore) == 0:
            return 0, []

        return self._pesoMigliore, self._soluzioneMigliore

    def ricorsione(self, parziale, soglia):
        peso = self.calcolaPeso(parziale)

        if peso >= self._pesoMigliore:
            return

        # Vincolo: il percorso deve contenere almeno 2 archi (almeno 3 nodi)
        if len(parziale) >= 3:
            if peso < self._pesoMigliore:
                self._pesoMigliore = peso
                self._soluzioneMigliore = copy.deepcopy(parziale)

        # Esploro i vicini dell'ultimo magazzino
        for vicino in self.G.neighbors(parziale[-1]):
            if vicino not in parziale:
                peso_arco = self.G[parziale[-1]][vicino]["weight"]
                if peso_arco > soglia:
                    parziale.append(vicino)
                    self.ricorsione(parziale, soglia)
                    parziale.pop()

    def calcolaPeso(self, cammino):
        peso = 0

        for i in range(len(cammino) - 1):
            luogo1 = cammino[i]
            luogo2 = cammino[i + 1]
            peso += self.G[luogo1][luogo2]["weight"]

        return peso


