"""RESEARCH ONLY — NOT DEPLOYED. Local stream integrity fixture.

Original NULLADIT experiment; not a protocol, encrypted transport, or production
parser. No network listener, identities, real messages or packet capture.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Reference: Python Software Foundation, "socket — Low-level networking
interface", Python 3.12 documentation (living reference, consulted 2026-12-03),
https://docs.python.org/3.12/library/socket.html — socketpair, sendall, recv.
Existing project scheduler is reused; no third-party code or dependencies.
"""
import random
import socket
import unittest

import pelavium_v1 as pool


def receive_fixture_cell(sock):
    # Test harness only. A byte stream may split or join application writes.
    parts = bytearray()
    while len(parts) < pool.CELL_BYTES:
        chunk = sock.recv(min(257, pool.CELL_BYTES - len(parts)))
        if not chunk:
            if parts:
                raise EOFError("Incomplete fixture cell")
            return None
        parts.extend(chunk)
    return bytes(parts)


def scheduler_for(seed):
    rng = random.Random(seed)
    scheduler = pool.AccumulatedPoolScheduler(
        messaging_only=True,
        random_sources={d: random.Random(seed + i + 1)
                        for i, d in enumerate(pool.DIRECTIONS)},
        random_bytes=rng.randbytes,
    )
    token = bytes(32)
    scheduler.enroll_registered_wallet(token, now=0)
    return scheduler, token, rng


class LocalStreamIntegrity(unittest.TestCase):
    def test_serialized_cells_survive_split_and_joined_local_writes(self):
        sent = received = genuine = cover = 0
        for i, direction in enumerate(pool.DIRECTIONS):
            scheduler, token, rng = scheduler_for(20261203 + i)
            sender, receiver = socket.socketpair()
            with sender, receiver:
                sender.settimeout(2)
                receiver.settimeout(2)
                for group in range(16):
                    cells = [scheduler.emit_real(direction, token,
                                                 rng.randbytes(pool.CELL_BYTES),
                                                 now=group)
                             for _ in range(3)]
                    cells.append(scheduler.allocate_cover(direction, now=group))
                    wires = [cell.serialized() for cell in cells]
                    self.assertEqual([len(wire) for wire in wires],
                                     [pool.CELL_BYTES] * 4)
                    self.assertTrue(all(cell.cover_authorization is None
                                        for cell in cells))
                    # Split one application write, join another pair. Exact
                    # recv boundaries are intentionally not asserted.
                    sender.sendall(wires[0][:137])
                    sender.sendall(wires[0][137:])
                    sender.sendall(wires[1] + wires[2])
                    sender.sendall(wires[3])
                    sent += sum(map(len, wires))
                    for expected in wires:
                        actual = receive_fixture_cell(receiver)
                        self.assertEqual(actual, expected)
                        received += len(actual)
                    genuine += 3
                    cover += 1
                sender.shutdown(socket.SHUT_WR)
                self.assertIsNone(receive_fixture_cell(receiver))
            self.assertEqual(scheduler.cover_share(direction), .25)
            self.assertEqual(scheduler._reward_authorizations[direction], {})
        self.assertEqual((genuine, cover), (96, 32))
        self.assertEqual(sent, 128 * pool.CELL_BYTES)
        self.assertEqual(received, sent)
        print(f"LOCAL_STREAM genuine={genuine} cover={cover} sent={sent} "
              f"received={received}", flush=True)

    def test_partial_cell_at_eof_is_not_delivered(self):
        for length in (1, 137, pool.CELL_BYTES - 1):
            with self.subTest(length=length):
                sender, receiver = socket.socketpair()
                with sender, receiver:
                    sender.settimeout(2)
                    receiver.settimeout(2)
                    sender.sendall(bytes(pool.CELL_BYTES) + bytes(length))
                    sender.shutdown(socket.SHUT_WR)
                    self.assertEqual(receive_fixture_cell(receiver),
                                     bytes(pool.CELL_BYTES))
                    with self.assertRaises(EOFError):
                        receive_fixture_cell(receiver)
