from typing import Dict, Any

from elasticsearch import AsyncElasticsearch, NotFoundError


class UniversalElasticRepository:
    def __init__(self, es_client: AsyncElasticsearch, index: str):
        self.es = es_client
        self.index = index

    async def create(self, document_id: int, document_data: Dict[str, Any]):
        return await self.es.index(
            index=self.index,
            id=document_id,
            document=document_data,
            refresh=True
        )

    async def update(self, document_id: int, document_data_update: Dict[str, Any]):
        return await self.es.update(
            index=self.index,
            id=document_id,
            body={"doc": document_data_update},
            refresh=True
        )

    async def delete(self, document_id: str):
        try:
            return await self.es.delete(
                index=self.index,
                id=document_id,
                refresh=True
            )
        except NotFoundError:
            return None

    async def search(self, query, size:int=10, page:int=1):
        return await self.es.search(index=self.index, query=query, size=size, from_=(page-1)*size)

    async def search_by_name(self, name: str, size:int=10, name_param: str="name"):
        if not name or name.strip() == "":
            query = {"match_all": {}}
        else:
            query = {
                "bool": {
                    "should": [
                        {
                            "match_phrase_prefix": {
                                name_param: {
                                    "query": name,
                                    "boost": 2.0
                                }
                            }
                        },
                        {
                            "match": {
                                name_param: {
                                    "query": name,
                                    "fuzziness": "AUTO",
                                    "operator": "and"
                                }
                            }
                        }
                    ]
                }
            }
        return await self.search(query=query, size=size)