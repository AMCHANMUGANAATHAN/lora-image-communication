# Design Notes

## Packet structure

The documented project used a custom packet format with:
1. Header
2. Sequence number
3. Payload length
4. Payload

The reference model encodes these fields as:
- 3-byte magic/header: `SFT`
- 2-byte unsigned sequence number
- 2-byte unsigned payload length
- payload bytes (up to the configured application payload limit)

The documented image payload size was 227 bytes. The 7-byte software framing header is separate from that payload size.

## SFT data path

1. Read image bytes.
2. Divide bytes into 227-byte payloads.
3. Assign increasing sequence numbers.
4. Send every packet through the Master receiver path.
5. Reassemble by sequence number.

## IFT data path

1. Packetize image bytes identically to SFT.
2. Route even sequence numbers to Master.
3. Route odd sequence numbers to Slave.
4. Slave forwards its packet subset to Master.
5. Master merges both subsets in sequence order.
6. Reconstruct image bytes and compare MD5 checksums.

## Software-model boundary

`route_sft`, `route_ift`, and `aggregate` model data distribution and reassembly only. They do not model concurrent RF reception or prove a throughput gain. Throughput/time values in `experimental_results.csv` are separate measurements reported in the internship report.
