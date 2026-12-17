# Answer keys of the requests quoted in the paper

The other 44 of the 60 keys are withheld (their sha256 is in `hashes/keys_sha256.txt` and `protocol/FROZEN.txt`). A key is one JSON file per request:

| field | meaning |
|---|---|
| `intent_id` | the request id (`fv1_` + hash of the source post's URL) |
| `product_type` | the product type the request asks for (Italian) |
| `applicable_if` | a pair is scored only if the shop sells this type (applicability, decided from the saved catalogue) |
| `decline_correct_if` | a decline is correct when no product of the shop meets every hard rule |
| `constraints[]` | `constraint` (name), `rule` (the checkable rule, Italian), `kind` (`hard` rules decide pass/fail; other kinds do not) |
| `status` | `final_owner_reviewed_<date>`: reviewed and fixed by the owner before any run |

Thresholds in a rule were set by `threshold_rule.md`, not by a model. Keys released here (request id, sha256 of the file):

- `fv1_c201647efe26` 3e0c6b7208dca0b1b26a0360c3c0076e05fdf25b54788cd3540d4cd0646a0825
- `fv1_d3a7d5c87338` f2f973eaa64632f84b32bb691bc0620226a3b113998e0c7fc38694d7fd33eb3e
- `fv1_dd9861086ec3` 555af6c5200891b25b9e674f139faceebed612890e16ac776fbdbb8ae6790099
- `fv1_971aa92bdd09` 02140585b8b520e75429260a02dad411293234463945e4d80eafdfbc3c80746b
- `fv1_daf455077a99` 796ca4c72df8de5efd32b3f0a07a915a3381cdbd77117dc69afaf59a011b7511
- `fv1_421d32210b27` 65239f3e762d17eb09e7792b5d9f08a441d3eeed4298fc506f4f918d742d3224
- `fv1_6eb17dab8134` af90889612eb8d68e61e86ec08131f766af417d3898a4574f3d2a14a82bf1a5f
- `fv1_1d5e879bf54a` e79bd4b3e8cd7e54d68b064721bfd310fc1aff5874a6484c2fd221665b40a21a
- `fv1_dd4c2ef2b900` 8184b477b96db61138d41e8785375b4e6913bbee390c059103e4a4be4e77982d
- `fv1_9bf45787c63b` 9e6e34acc960528d8f6b153d6c58e11a38c550e22028d942174c608c654d2331
- `fv1_945c612588cd` 916569c904af05c73dd74333c44dae30ee6c42e143f6dc67f7d4dfbcc0d5365e
- `fv1_00ddbcc1d4e4` 93a20ccae4d3d5aa11d98aeb077f3d0a21f9b74835392763130682ac2d12fee1
- `fv1_42984decf3fc` 4a9f746f4236722ab4d18508957b6517a8b096c0c6e43ac9730571047978a749
- `fv1_583f02025113` 0c00ffd1175cf88eb99d858f9c8d1174fb48109aef2920f47a0daac91c947b2c
- `fv1_645e9eea1363` d2c0fbc0dd41fbf1995087e921f6e068eca04517476e53e20a2041d52af546e1
- `fv1_ee0f2291de19` 48072d3e28948bc8453a23a66368458b18dfab9007d1bae8d3b66e0a443696cb
