# Voucher codes

- R1 A voucher code has 8 characters: 7 from A-Z and 2-9 without I and O, then one check character.
- R2 The check character is ALPHABET[sum(position * index) % 32], where position counts from 1, index is the character's
  place in ALPHABET, and ALPHABET is "ABCDEFGHJKLMNPQRSTUVWXYZ23456789".
- R3 Typed codes may contain spaces, dashes and lower case letters; these are accepted.
- R4 If a code is wrong, then the system shall say why: "length", "character" or "checksum", in this order of priority.
- R5 A code can be redeemed once.
