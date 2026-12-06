// SHA-256, single block, ASCII 0..55 bytes. NIST FIPS 180-4 sections 4-6.
// Independently implemented; not a NIST-validated cryptographic module.
__constant uint K[64] = {
 0x428a2f98U,0x71374491U,0xb5c0fbcfU,0xe9b5dba5U,0x3956c25bU,0x59f111f1U,0x923f82a4U,0xab1c5ed5U,
 0xd807aa98U,0x12835b01U,0x243185beU,0x550c7dc3U,0x72be5d74U,0x80deb1feU,0x9bdc06a7U,0xc19bf174U,
 0xe49b69c1U,0xefbe4786U,0x0fc19dc6U,0x240ca1ccU,0x2de92c6fU,0x4a7484aaU,0x5cb0a9dcU,0x76f988daU,
 0x983e5152U,0xa831c66dU,0xb00327c8U,0xbf597fc7U,0xc6e00bf3U,0xd5a79147U,0x06ca6351U,0x14292967U,
 0x27b70a85U,0x2e1b2138U,0x4d2c6dfcU,0x53380d13U,0x650a7354U,0x766a0abbU,0x81c2c92eU,0x92722c85U,
 0xa2bfe8a1U,0xa81a664bU,0xc24b8b70U,0xc76c51a3U,0xd192e819U,0xd6990624U,0xf40e3585U,0x106aa070U,
 0x19a4c116U,0x1e376c08U,0x2748774cU,0x34b0bcb5U,0x391c0cb3U,0x4ed8aa4aU,0x5b9cca4fU,0x682e6ff3U,
 0x748f82eeU,0x78a5636fU,0x84c87814U,0x8cc70208U,0x90befffaU,0xa4506cebU,0xbef9a3f7U,0xc67178f2U
};
inline uint ror(uint x, uint n) { return (x >> n) | (x << (32U-n)); }
inline void hash_one(__global const uchar *payload, uint offset, uint length, __private uint *h) {
    uint w[64];
    for (uint j=0;j<16;j++) w[j]=0;
    for (uint j=0;j<length;j++) w[j>>2] |= ((uint)payload[(size_t)offset+j]) << (24U-8U*(j&3U));
    w[length>>2] |= 0x80U << (24U-8U*(length&3U));
    w[15] = length*8U; // high length word is zero for <=55 bytes
    for (uint j=16;j<64;j++) {
        uint x=w[j-15], y=w[j-2];
        uint s0=ror(x,7)^ror(x,18)^(x>>3);
        uint s1=ror(y,17)^ror(y,19)^(y>>10);
        w[j]=w[j-16]+s0+w[j-7]+s1;
    }
    uint a=0x6a09e667U,b=0xbb67ae85U,c=0x3c6ef372U,d=0xa54ff53aU;
    uint e=0x510e527fU,f=0x9b05688cU,g=0x1f83d9abU,z=0x5be0cd19U;
    for (uint j=0;j<64;j++) {
        uint t1=z+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^((~e)&g))+K[j]+w[j];
        uint t2=(ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c));
        z=g;g=f;f=e;e=d+t1;d=c;c=b;b=a;a=t1+t2;
    }
    h[0]=a+0x6a09e667U;h[1]=b+0xbb67ae85U;h[2]=c+0x3c6ef372U;h[3]=d+0xa54ff53aU;
    h[4]=e+0x510e527fU;h[5]=f+0x9b05688cU;h[6]=g+0x1f83d9abU;h[7]=z+0x5be0cd19U;
}
__kernel void sha256_digest(__global const uchar *payload, __global const uint *offsets,
 __global const uint *lengths, const uint count, __global uchar *digests) {
    size_t i=get_global_id(0); if(i>=count) return;
    uint h[8]; hash_one(payload,offsets[i],lengths[i],h);
    for(uint j=0;j<32;j++) digests[32*i+j]=(uchar)(h[j>>2]>>(24U-8U*(j&3U)));
}
__kernel void sha256_match(__global const uchar *payload, __global const uint *offsets,
 __global const uint *lengths, const uint count, __global const uchar *target, __global uchar *flags) {
    size_t i=get_global_id(0); if(i>=count) return;
    uint h[8]; hash_one(payload,offsets[i],lengths[i],h);
    uint match=1;
    for(uint j=0;j<32;j++) match &= ((uchar)(h[j>>2]>>(24U-8U*(j&3U))) == target[j]);
    flags[i]=(uchar)match;
}
