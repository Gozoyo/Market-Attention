# Round 6.3 (attempt): every backtest and its ID

- 39410093: the Round 6 engine plus three options, `vc` (volatility cap, in percent), `mf200` (no stock exposure while SPY is below its 200-day average) and `hs` (share of NAV shorted in SPY under the same condition, in percent). Code in `qc/round6_3/main.py`.
- 38861789: the Round 5 ETF trend sleeve with its code unchanged (`qc/round5/trend_sleeve_v2.py`); only the start and end dates differ.
- 39411642: BIL buy-and-hold, used as the cash return. Code in `qc/round6_3/cash_series.py`.

117 completed backtests.

| QC project | Parameters | Backtest ID |
|---|---|---|
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200@IS` | `c82f5fb64f014abb030d16bb91de4031` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200@covid` | `d0518e53f09dcd4a2262fe20fdd8a4a1` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200@lday` | `eabfb48a862378b9fbd2c2f8de5c1c2c` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200@oosA` | `70f3d5b2a107caf38a08fade77e42749` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200@oosB` | `ffa3c53034a640ed240362e8bcf76d25` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200@oosC` | `17a1a9ed036ac28b82b75e1e3efb304c` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12_mf200@IS` | `4340379ec83464ff8515db9bec81be95` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12_mf200@covid` | `83a14a9dd7dfb8922295652da23b43c9` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12_mf200@lday` | `a74d4a812c9bde52788ffdb419feb318` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12_mf200@oosA` | `c55f546f35f1cbc59f2ea62110c5cdda` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12_mf200@oosB` | `61aea3f095a362ce947b1e03620bf844` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12_mf200@oosC` | `286f020cf6659df6a94048deb3cc3f72` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc15_mf200@IS` | `642c0dbe7c8128ecd7631be94229a0ef` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc15_mf200@covid` | `4f4456c1e39b12610ac313dba1b548b5` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc15_mf200@lday` | `e10724ea92ac38ff811aa1cf7fbeba98` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc15_mf200@oosA` | `edca7014003a8852f2d5217d2f61edb6` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc15_mf200@oosB` | `88deb125d7a3d8ef9500b06740545de7` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc15_mf200@oosC` | `0fe109b4fc0c40f6c6de9f6c221e14e0` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200@IS` | `7160a19b1e2a886d1e7b451e76cc3161` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200@covid` | `04f99d1ac57b11fa5b6572a80357b5b2` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200@lday` | `2180364d3f1c6a4a048512097e3c744a` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200@oosA` | `a763c37a0639b3c28a892e91e585c955` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200@oosB` | `1b351b3b06da709086200e215f54eb53` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200@oosC` | `d23ee8d6122c31726ff4894292c230ec` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10@IS` | `4fe89a79e3a76c51009f84c2c9808620` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10@covid` | `4faf323c0eb62eca5aacae1c56b700a8` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10@lday` | `4ab24a208aee97996690bedad5f55a3e` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10@oosA` | `260c81968f951150fa6252a476e6d85e` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10@oosB` | `f9a2f7e53fb06724f962516e8d5c5532` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10@oosC` | `4baa6b72418b3821df5510d503e88422` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_hs50@oosB` | `e0af873824c37b19b662d65fbcd1b3b6` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200_hs30@IS` | `0f13ce10be39e165ad0c7dbdc70da3fd` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200_hs30@oosA` | `86bc942def48d90000ff9a82ae65c63f` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc10_mf200_hs30@oosB` | `a840b30de8acf4e4fccbf1105efbb9f2` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12@IS` | `ce38d1609da16820e16ea76644e77ad6` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12@covid` | `1bb0bdd50dfa63938ce68d055d4cdaaf` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12@lday` | `768ef1fcf8674cff00e18b6f7ceaf55b` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12@oosA` | `65d0b24307b6873cb2ec47f74bf6885b` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12@oosB` | `64cca5f5576285bfde9783af52ccefdd` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc12@oosC` | `7ce2591cedbe1a450641c62f36471add` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc15@oosC` | `b61f005d40b68f8cd2d38362ebb2fc61` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc15_mf200_hs30@oosB` | `851da16a4d06b41da08ed98155d60284` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6@IS` | `38039207a2330145dd848c576587243d` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6@covid` | `5e359d852bb184d361c69cbf6c8a189f` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6@lday` | `c356c872c3e33c8a51cc4496073a5ca7` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6@oosA` | `434258ee7a5d2e7bda8c1a8775885266` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6@oosB` | `b421de3f6a8abd991e27057ab56b3d50` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6@oosC` | `442caa1830cb26219d1e317afbd2392b` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6_hs50@IS` | `518b21e051e1dc4c2c3a957412e3963d` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6_hs50@oosA` | `143b55331448a7bfd6121c1b5ee4e9cc` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6_hs50@oosB` | `1b650af129dcf98d36ba1795e1327ae9` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6_mf200_hs30@IS` | `c67297398039ebb83fc52eb07ba7a73f` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6_mf200_hs30@oosA` | `de04214389409aa0f3ea8cf3b8c99340` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc6_mf200_hs30@oosB` | `a4f8bcaead3fd88ecd2784ade0e8f633` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7@IS` | `61513907d207dfc21a690a3505952213` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7@covid` | `5576027b399bd84cb89b734a6ce387b1` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7@lday` | `f70576362c97accf3484d39aeb3a51ff` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7@oosA` | `053aa814236734b7bfb3ef8378aa6db4` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7@oosB` | `cf6460a4245351bcd6ebd03ccb8c6d9e` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7@oosC` | `f768b8e43e02a8ca7be3c52f34737c52` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_hs30@oosB` | `8d5a08707d32c99fc92a052c15955ffa` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_hs50@IS` | `6fbe7e8449a300d8cbcb5eeeb7df0c8e` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_hs50@oosA` | `7b7bd6f395aade072aa42db67272c7f1` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_hs50@oosB` | `922c4663c6a1bd1f0c15bf3dcb1612ff` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_hs50@oosC` | `cd219cff00c49321e7cca36fbe24562c` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_hs60@IS` | `b05fd2a5935a7b21c20edbd0177bbacf` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_hs60@oosA` | `223851df4699dc11515ee06e904fe8a1` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_hs60@oosB` | `f71252d61f0fd038d0e94e76ea5e89f4` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_mf200_hs30@IS` | `b1420211892def0ad61e596194bfe571` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_mf200_hs30@oosA` | `8eb7105f98779c8cb555fdf726d37c5c` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7_mf200_hs30@oosB` | `6db2affd04c7aefc262a8dc1260fd16c` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8@IS` | `5fc44a0d05c9d8de1fd6494ac7b405c5` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8@covid` | `50d6bf2d64ca88ae1f7a4617fd507b84` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8@lday` | `34b6fd72f1eeec43d49b913ff63b20ce` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8@oosA` | `960d6dbd2cab624cc5a63bc499a73582` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8@oosB` | `bfaf9f87560097725089b9a3ec05c365` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8@oosC` | `1045330d7bfa1cd06d856e6b94c41f46` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_hs30@oosB` | `f8fd428118af242767850a5f2e680956` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_hs50@oosB` | `db611f8615699978540f901705fa2d0c` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200_hs20@oosB` | `ba6bf261ef7189ef454dc908dbf3f4e7` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200_hs30@IS` | `1139ea4c991c449a5e436b6df99fa7da` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200_hs30@oosA` | `8a32c04bca2c875634c4bc9161348356` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200_hs30@oosB` | `296fe91b61d338836ca88a891291d7a3` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200_hs30@oosC` | `b1a77a263069509c9460f91531b2ca9c` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200_hs40@IS` | `073f5db845c930a3c4bda516ae65e41a` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200_hs40@oosA` | `8326116ebff50a08ac946fd7ab6c7035` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc8_mf200_hs40@oosB` | `ba0618b689708298c2570a11885eadaf` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc9@IS` | `788ed0e5e9757eac5e45b9ba21b232fe` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc9@covid` | `d835c7d582d2ade32bd730491a6a37de` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc9@lday` | `98f9b2147ed620ff9d39974f942e91ea` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc9@oosA` | `6cfb451ebdc610a58def4d4b20c1c094` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc9@oosB` | `fc44d34453ca5402c762fd2e980a98c8` |
| 39410093 | `run = F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc9@oosC` | `b92a5d999577aecae4cf23e2f219c7f1` |
| 38861789 | `signal = hop, side = lo, start = 2015-01-01, end = 2019-12-31` | `76ae31741cebcbe60d84ed0ae48c4fa9` |
| 38861789 | `signal = hop, side = lo, start = 2020-02-01, end = 2020-08-01` | `94230dc0dcdcb70c79679102f9da5bf2` |
| 38861789 | `signal = hop, side = lo, start = 2025-01-01, end = 2025-07-01` | `043eabb2a2913b9fcd58fda2a8037da2` |
| 38861789 | `signal = hop, side = lo, start = 2024-01-01, end = 2024-07-01` | `e057896d1927c22d69f3a84601ee233e` |
| 38861789 | `signal = hop, side = lo, start = 2022-04-01, end = 2022-10-01` | `3fbadb8c00122ffd814dfe47f00c838c` |
| 38861789 | `signal = hop, side = lo, start = 2026-05-01, end = 2026-11-01` | `eaa6ede01c87c9398fc1df31c1ae23c6` |
| 38861789 | `signal = hop, side = ls, start = 2015-01-01, end = 2019-12-31` | `4f302acc7cc96c477b62ec0544ab2f4a` |
| 38861789 | `signal = hop, side = ls, start = 2020-02-01, end = 2020-08-01` | `8138f60d03d198c4ae93d76ad5d73e0b` |
| 38861789 | `signal = hop, side = ls, start = 2025-01-01, end = 2025-07-01` | `761fb6f859de61cfa300494a4dcc0fb5` |
| 38861789 | `signal = hop, side = ls, start = 2024-01-01, end = 2024-07-01` | `cfc73d839a0f56a2e5a26f5b21c51a30` |
| 38861789 | `signal = hop, side = ls, start = 2022-04-01, end = 2022-10-01` | `da87f61a62466f417a7e87379961f5d2` |
| 38861789 | `signal = hop, side = ls, start = 2026-05-01, end = 2026-11-01` | `9dc4b03a5357dd18331e8ebd6e4af34e` |
| 38861789 | `signal = mop, side = ls, start = 2015-01-01, end = 2019-12-31` | `de4440584e6e414b5dc4d5371e1034b5` |
| 38861789 | `signal = mop, side = ls, start = 2020-02-01, end = 2020-08-01` | `7f51e03b3f5ac3c9da34915516e8eef5` |
| 38861789 | `signal = mop, side = ls, start = 2025-01-01, end = 2025-07-01` | `83ba14f18ecaf7e0e9983943ec00b6d4` |
| 38861789 | `signal = mop, side = ls, start = 2024-01-01, end = 2024-07-01` | `7af3245f5145c3c0c4f8bd19852f2ed4` |
| 38861789 | `signal = mop, side = ls, start = 2022-04-01, end = 2022-10-01` | `42863d0ae0a9356ffe771d78ffacaea3` |
| 38861789 | `signal = mop, side = ls, start = 2026-05-01, end = 2026-11-01` | `22905a0b4b3b256b19616e977905d5e4` |
| 39411642 | `start = 2015-01-01, end = 2019-12-31` | `0f9e79704f83f614ae540cda9e4b424d` |
| 39411642 | `start = 2020-02-01, end = 2020-08-01` | `f5f978e9bd5b7826f3c95b24c6f330ac` |
| 39411642 | `start = 2025-01-01, end = 2025-07-01` | `d825a36f7a57c8bd15332049ad6a03c7` |
| 39411642 | `start = 2024-01-01, end = 2024-07-01` | `f6bbba8616fe868c89c1d59a75bb866f` |
| 39411642 | `start = 2022-04-01, end = 2022-10-01` | `87bb49f2d105db9fa2ad288dd416a4b4` |
| 39411642 | `start = 2026-05-01, end = 2026-11-01` | `4fa0ba1696b43311371c8c94a441696c` |
