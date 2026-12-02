from marketplace_split import BuyerUpdate, SellerAsset, build_handoff


def test_bucket_decides_the_buyer_checkout_experience():
    seller = SellerAsset("sku-7", "Notebook", 2)
    buyer = BuyerUpdate("buyer-17", "buyer@example.com", "Ready")

    result = build_handoff("order-91", seller, buyer, "guided-checkout")

    assert result.order_id == "order-91"
    assert result.buyer.user_id == "buyer-17"
    assert result.experience == "guided-checkout"
