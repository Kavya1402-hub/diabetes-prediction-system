// SPDX-License-Identifier: MIT
pragma solidity 0.8.24;

contract RecordProof {
    address public immutable owner = msg.sender;
    struct Proof { bytes32 digest; uint256 time; }
    mapping(bytes32 => Proof) public proofs;

    function register(bytes32 id, bytes32 digest) external {
        require(msg.sender == owner, "not allowed");
        require(proofs[id].time == 0, "already registered");
        proofs[id] = Proof(digest, block.timestamp);
    }

    function verify(bytes32 id, bytes32 digest) external view returns (bool) {
        return proofs[id].time != 0 && proofs[id].digest == digest;
    }
}
