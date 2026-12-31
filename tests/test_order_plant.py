from async_rithmic import RithmicClient, protocol_buffers as pb


# Frames encoded with the RProtocol 0.90 schemas, independent of the client decoder.
async def test_account_risk_update_preserves_product_fields():
    client = RithmicClient("user", "password", "system", "app", "1", "localhost")
    plant = client.plants["order"]
    updates = []
    client.on_account_and_user_update += updates.append

    frame = bytes.fromhex(
        "00000027 ea9831 024553 c2994b 024131 98b64b e602 "
        "cad24c 04312e3235 dad44c 03353030 e2d44c 03353530"
    )
    await plant._process_response(plant._convert_bytes_to_response(frame))

    update, = updates
    assert (update.account_id, update.product_code) == ("A1", "ES")
    assert (update.buy_margin_rate, update.sell_margin_rate) == ("500", "550")
    assert update.commission_fill_rate == "1.25"

    # Template 76 is a distinct account message, not a product risk update.
    account = bytes.fromhex("00000012 92994b 0464656d6f c2994b 024131 98b64b 4c")
    assert isinstance(plant._convert_bytes_to_response(account), pb.user_account_update_pb2.UserAccountUpdate)


def test_exchange_fill_includes_reported_commission_rate(order_plant_mock):
    frame = bytes.fromhex("00000018 baee35 03313233 c8814b 05 98b64b e002 cad24c 04312e3235")
    fill = order_plant_mock._convert_bytes_to_response(frame)
    assert fill.notify_type == fill.FILL
    assert fill.fill_id == "123"
    assert fill.commission_fill_rate == "1.25"
