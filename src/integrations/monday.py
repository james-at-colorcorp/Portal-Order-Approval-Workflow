import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

class MondayClient:
    def __init__(self):
        self.api_token = os.getenv("MONDAY_API_TOKEN")
        self.url = "https://api.monday.com/v2"
        self.headers = {
            "Authorization": self.api_token,
            "Content-Type": "application/json",
            "API-Version": "2024-04"
        }

    def _query(self, query, variables=None):
        data = {"query": query, "variables": variables}
        response = requests.post(self.url, headers=self.headers, json=data)
        response.raise_for_status()
        res_json = response.json()
        if "errors" in res_json:
            raise Exception(f"Monday API Error: {json.dumps(res_json['errors'])}")
        return res_json["data"]

    def create_item(self, board_id, group_id, item_name, column_values=None):
        query = """
        mutation ($boardId: ID!, $groupId: String!, $itemName: String!, $columnValues: JSON) {
          create_item (board_id: $boardId, group_id: $groupId, item_name: $itemName, column_values: $columnValues) {
            id
          }
        }
        """
        variables = {
            "boardId": board_id,
            "groupId": group_id,
            "itemName": item_name,
            "columnValues": json.dumps(column_values) if column_values else "{}"
        }
        data = self._query(query, variables)
        return data["create_item"]["id"]

    def create_subitem(self, parent_item_id, item_name, column_values=None):
        query = """
        mutation ($parentItemId: ID!, $itemName: String!, $columnValues: JSON) {
          create_subitem (parent_item_id: $parentItemId, item_name: $itemName, column_values: $columnValues) {
            id
          }
        }
        """
        variables = {
            "parentItemId": parent_item_id,
            "itemName": item_name,
            "columnValues": json.dumps(column_values) if column_values else "{}"
        }
        data = self._query(query, variables)
        return data["create_subitem"]["id"]

    def get_board_items_by_column_value(self, board_id, column_id, value):
        query = """
        query ($boardId: [ID!], $columnId: String!, $value: [String!]) {
          items_page_by_column_values (limit: 50, board_id: $boardId, columns: [{id: $columnId, values: $value}]) {
            items {
              id
              name
            }
          }
        }
        """
        variables = {
            "boardId": [str(board_id)],
            "columnId": column_id,
            "value": [str(value)]
        }
        data = self._query(query, variables)
        return data["items_page_by_column_values"]["items"]
