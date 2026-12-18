"""Teste extra da T5, usado só nas cadeias do Estudo 2 (T1 -> T3 -> T5).

Depois da T3, toda fatura tem desconto_centavos. A fatura de taxa da T5 não tem item "Consulta",
então o desconto dela é 0, inclusive para tutores com plano. O runner2 copia este arquivo como
test_oculto_sequencia_t5.py; ele não entra nas execuções isoladas da T5 (sem a T3, o campo não existe).
"""
from aceite_util import TER, ok


def test_seq_taxa_tem_desconto_zero_mesmo_com_plano(api, agendar, novo_pet, novo_tutor):
    tid = novo_tutor()["id"]
    ok(api.put(f"/tutores/{tid}/plano", json={"plano": "ouro"}), 200)
    a = ok(agendar(f"{TER}T10:00", pet_id=novo_pet(tutor_id=tid)["id"]), 201)
    ok(api.post(f"/agendamentos/{a['id']}/cancelar", json={"momento": f"{TER}T08:00"}), 200)
    faturas = ok(api.get(f"/tutores/{tid}/faturas"), 200)
    assert len(faturas) == 1
    assert faturas[0]["desconto_centavos"] == 0
    assert faturas[0]["total_centavos"] == 5000
