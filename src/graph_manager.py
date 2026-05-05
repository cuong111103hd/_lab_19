from neo4j import GraphDatabase
from src.config import Config

class GraphManager:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            Config.NEO4J_URI, 
            auth=(Config.NEO4J_USER, Config.NEO4J_PASSWORD)
        )

    def close(self):
        self.driver.close()

    def add_triples(self, triples):
        with self.driver.session() as session:
            for t in triples:
                session.execute_write(self._create_relation, t.subject, t.relation, t.object)

    @staticmethod
    def _create_relation(tx, subject, relation, obj):
        query = (
            "MERGE (s:Entity {name: $subject}) "
            "MERGE (o:Entity {name: $obj}) "
            "MERGE (s)-[r:RELATION {type: $relation}]->(o) "
            "SET r.name = $relation"
        )
        tx.run(query, subject=subject, relation=relation, obj=obj)

    def get_2_hop_neighbors(self, entity_name):
        query = (
            "MATCH (e:Entity {name: $name})-[r1*1..2]-(neighbor) "
            "RETURN neighbor.name as name, labels(neighbor) as labels"
        )
        with self.driver.session() as session:
            result = session.run(query, name=entity_name)
            return [record["name"] for record in result]
            
    def clear_graph(self):
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
