"""
Handler: decrease stock
SPDX - License - Identifier: LGPL - 3.0 - or -later
Auteurs : Gabriel C. Ullmann, Fabio Petrillo, 2025
"""
import requests
from logger import Logger
from handlers.handler import Handler
from order_saga_state import OrderSagaState
from opentelemetry import trace

class DecreaseStockHandler(Handler):
    """ Handle the stock check-out of a given list of products and quantities. Trigger rollback of previous steps in case of failure. """

    def __init__(self, order_item_data):
        """ Constructor method """
        self.order_item_data = order_item_data
        super().__init__()

    def run(self):
        """Call StoreManager to check out from stock"""
        with tracer.start_as_current_span("handler-decrease-stock"):
            try:
                # Effectuer une requête à /stocks pour modifier le stock
                """
                POST my-api-gateway-address/stocks ...
                json={
                        "items": self.order_item_data,
                        "operation": "-"
                    },
                """
                payload = {
                    "items": self.order_item_data,
                    "operation": "-"
                }

                response = requests.put(
                    f"{config.API_GATEWAY_URL}/store-manager-api/stocks",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )

                if response_ok:
                    self.logger.debug("La sortie des articles du stock a réussi")
                    return OrderSagaState.CREATING_PAYMENT
                else:
                    self.logger.error(f"Erreur : {response_ok}")
                    return OrderSagaState.CANCELLING_ORDER
                
            except Exception as e:
                self.logger.error("La sortie des articles du stock a échoué : " + str(e))
                return OrderSagaState.CANCELLING_ORDER
        
    def rollback(self):
        """ Call StoreManager to revert stock check out (in other words, check-in the previously checked-out product and quantity) """
        # Effectuer une requête à /stocks pour modifier le stock
        with tracer.start_as_current_span("handler-rollback-decrease-stock"):
            try : 
                payload = {
                    "items": self.order_item_data,
                    "operation": "+"
                }

                reponse = request.put(
                    f"{config.API_GATEWAY_URL}/store-manager-api/stocks",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )

                if reponse.ok : 
                    self.logger.debug("Resaturation du stock OK")
                    return OrderSagaState.CANCELLING_ORDER
                else : 
                    self.logger.error(f"Erreur {response.status_code} lors de la restauration du stock : {response.text}")
                    return OrderSagaState.CANCELLING_ORDER
                
            except Exception as e:
                self.logger.error("La restauration du stock a échoué : " + str(e))

            return OrderSagaState.CANCELLING_ORDER