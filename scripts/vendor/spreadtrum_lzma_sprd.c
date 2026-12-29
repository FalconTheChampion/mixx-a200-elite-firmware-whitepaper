/*
 * SPDX-License-Identifier: Unlicense
 *
 * Standalone extraction harness based on the LZMA-SPRD decoder in
 * ilyakurdyukov/spreadtrum_flash/fphelper/lzmadec.h and its fphelper wrapper.
 * Upstream: https://github.com/ilyakurdyukov/spreadtrum_flash
 * The decoder logic is used under the upstream Unlicense; see ./UNLICENSE.
 * The CAPN/raw command-line wrapper is project-specific.
 */
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

#define RC_READ_BYTE if (src == src_end) goto err; a = *src++;
#define RC_NORMALIZE if (!(range >> 24)) { range <<= 8; RC_READ_BYTE code = code << 8 | a; }
#define RC_BIT(p) do { \
  RC_NORMALIZE \
  t2 = t0 = *p; t1 = t0 * (range >> 11); \
  bit0 = code < t1; \
  if (bit0) range = t1, t2 -= 2017; \
  else range -= t1, code -= t1; \
  *p = t0 - (t2 >> 5); \
} while (0)
#define BIT_TREE do { \
  value = 1; do { \
    p1 = p3 + value; RC_BIT(p1); \
    value <<= 1; if (!bit0) value++; \
  } while (value < n); \
  value -= n; \
} while (0)

static uint32_t decode_lzma_sprd(const uint8_t *src, size_t *src_size, uint8_t *dst, size_t *dst_size) {
  const uint8_t *src_end = src + *src_size;
  uint8_t *dst_start = dst, *dst_end = dst + *dst_size;
  uint32_t dict_size = 0, num_probs; uint64_t max_size = 0;
  uint16_t *probs = NULL, *p1, *p3;
  unsigned rep0 = 1, rep1 = 1, rep2 = 1, rep3 = 1;
  uint32_t lc, lp, pb, range = ~0u, code = 0, t0, t1, t2;
  uint32_t value = 0, state = 0, bit0, len, a, i, n, k;
  RC_READ_BYTE
  pb = a / 9; lc = a % 9; lp = pb % 5; pb /= 5;
  if (pb > 4 || lc > 8 || lp > 4) goto err;
  for (i = 0; i < 32; i += 8) { RC_READ_BYTE dict_size |= a << i; }
  for (i = 0; i < 64; i += 8) { RC_READ_BYTE max_size |= (uint64_t)a << i; }
  RC_READ_BYTE if (a) goto err;
  for (i = 0; i < 4; i++) { RC_READ_BYTE code = code << 8 | a; }
  if (dict_size < 0x1000) dict_size = 0x1000;
  num_probs = 1846 + (768u << (lc + lp));
  probs = malloc((size_t)num_probs * sizeof(*probs));
  if (!probs) goto err;
  for (i = 0; i < num_probs; i++) probs[i] = 1024;
  while (max_size != (uint64_t)(dst - dst_start)) {
    len = 0;
    k = (uint32_t)(dst - dst_start) & ((1u << pb) - 1);
    p3 = probs + state * 16 + k; RC_BIT(p3);
    if (bit0) {
      uint32_t offset;
      k = (uint32_t)(dst - dst_start) & ((1u << lp) - 1);
      k = k << lc | value >> (8 - lc);
      p3 = probs + 1846 + 768 * k;
      offset = i = 0;
      /* LZMA_SPRD_HACK: skip the matched-literal model after matches. */
      len = value = 1;
      do {
        i <<= 1;
        p1 = p3 + offset + (i & offset) + value; RC_BIT(p1);
        value <<= 1;
        if (bit0) offset &= ~i; else value++, offset &= i;
      } while (value < 256);
      state -= state < 4 ? state : state > 9 ? 6 : 3;
      value &= 255;
      goto copy;
    } else {
      p1 = probs + 192 + state;
      state = state < 7 ? 0 : 3;
      RC_BIT(p1);
      if (bit0) { rep3 = rep2; rep2 = rep1; rep1 = rep0; p1 = probs + 818; }
      else {
        p1 += 12; RC_BIT(p1);
        if (bit0) { p3 += 240; RC_BIT(p3); if (bit0) state |= 9, len = 1; }
        else {
          p1 += 12; RC_BIT(p1);
          if (bit0) n = rep1;
          else { p1 += 12; RC_BIT(p1); if (bit0) n = rep2; else n = rep3, rep3 = rep2; rep2 = rep1; }
          rep1 = rep0; rep0 = n;
        }
        if (!len) p1 = probs + 1332, state |= 8; else state |= 9;
      }
      if (!len) {
        len = 2; n = 8; p3 = p1 + k * 8 + 2; RC_BIT(p1);
        if (!bit0) { p1++; len = 10; p3 += 128; RC_BIT(p1); if (!bit0) n = 256, p3 = p1 + n + 1, len += 8; }
        BIT_TREE; len += value;
        if (state < 4) {
          state += 7; n = 64; p3 = probs + 304 + (len < 6 ? len : 5) * n; BIT_TREE; rep0 = value;
          if (rep0 > 3) {
            n = (value >> 1) - 1; i = 1u << n;
            rep0 = (2 | (value & 1)) << n;
            if (n < 6) p3 = probs + 687 + rep0 - value;
            else { do { RC_NORMALIZE i >>= 1; range >>= 1; if (code >= range) code -= range, rep0 += i; } while (i != 16); p3 = probs + 802; }
            n = value = 1;
            do { p1 = p3 + value; value <<= 1; RC_BIT(p1); if (!bit0) value++, rep0 |= n; n <<= 1; } while (value < i);
          }
          rep0++;
        }
      }
      if (!rep0 || rep0 > dict_size || rep0 > (uint32_t)(dst - dst_start)) goto err;
      if (max_size - (uint64_t)(dst - dst_start) < len) goto err;
      do { value = *(dst - rep0);
copy:   if (dst == dst_end) goto err; *dst++ = (uint8_t)value;
      } while (--len);
    }
  }
  RC_NORMALIZE
  *src_size = src_end - src; *dst_size = (size_t)(dst - dst_start); free(probs); return code;
err:
  *src_size = src_end - src; *dst_size = (size_t)(dst - dst_start); if (probs) free(probs); return ~0u;
}

static uint32_t rd32(const uint8_t *p){return (uint32_t)p[0]|(uint32_t)p[1]<<8|(uint32_t)p[2]<<16|(uint32_t)p[3]<<24;}
static uint64_t rd64(const uint8_t *p){return (uint64_t)rd32(p)|(uint64_t)rd32(p+4)<<32;}
static int decode_one(const uint8_t *src, size_t srcn, uint8_t *dst, size_t dstcap, size_t *outn) {
  size_t insz=srcn, outsz=dstcap;
  uint32_t maxhi=rd32(src+9), want=rd32(src+5);
  if(maxhi || rd64(src+5)>dstcap || want>dstcap) return -2;
  uint32_t err=decode_lzma_sprd(src,&insz,dst,&outsz);
  *outn=outsz;
  return err ? -3 : (outsz==want ? 0 : -4);
}
int main(int argc,char **argv){
  if (argc < 2) { fprintf(stderr,"usage: %s capn input base output | raw input offset packed_size output_size output\n",argv[0]); return 2; }
  const char *mode=argv[1];
  if (!strcmp(mode,"capn")) {
    if(argc!=5){fprintf(stderr,"usage: %s capn input base output\n",argv[0]);return 2;}
    FILE *f=fopen(argv[2],"rb"); if(!f){perror("fopen");return 2;}
    fseek(f,0,SEEK_END); long n=ftell(f); rewind(f); uint8_t *buf=malloc(n); if(!buf||fread(buf,1,n,f)!=(size_t)n){fprintf(stderr,"read failed\n");return 2;} fclose(f);
    unsigned base=(unsigned)strtoul(argv[3],NULL,0); if(base+16>(unsigned)n){fprintf(stderr,"base outside input\n");return 2;}
    uint32_t magic=rd32(buf+base), data_size=rd32(buf+base+8), count=rd32(buf+base+12);
    if(magic!=0x4e504143 || data_size<16 || count==0 || (uint64_t)base+data_size+(uint64_t)count*4>(unsigned)n){fprintf(stderr,"bad CAPN header\n");return 2;}
    uint32_t *offs=calloc(count+1,sizeof(uint32_t));
    for(unsigned i=0;i<count;i++) offs[i]=rd32(buf+base+data_size+i*4);
    offs[count]=data_size;
    FILE *o=fopen(argv[4],"wb"); if(!o){perror("output");return 2;}
    uint64_t total=0; int fail=0;
    for(unsigned i=0;i<count;i++){
      if(offs[i]<16 || offs[i+1]<offs[i] || offs[i+1]>data_size){fprintf(stderr,"bad offset row %u\n",i);fail=1;break;}
      const uint8_t *chunk=buf+base+offs[i]; size_t packed=offs[i+1]-offs[i];
      if(packed<18){fprintf(stderr,"short chunk %u\n",i);fail=1;break;}
      uint32_t outsz=rd32(chunk+5); if(outsz==0 || outsz>0x10000){fprintf(stderr,"invalid output size at %u: %u\n",i,outsz);fail=1;break;}
      uint8_t *out=malloc(outsz); size_t got=0;
      int rc=decode_one(chunk,packed,out,outsz,&got);
      if(rc || got!=outsz){fprintf(stderr,"chunk %u decode error %d got %zu expected %u packed=%zu\n",i,rc,got,outsz,packed);free(out);fail=1;break;}
      if(fwrite(out,1,got,o)!=got){fprintf(stderr,"write failed\n");free(out);fail=1;break;}
      free(out); total+=got;
      if((i+1)%100==0 || i+1==count) fprintf(stderr,"%u/%u chunks, %llu bytes\r",i+1,count,(unsigned long long)total);
    }
    fclose(o); free(offs); free(buf);
    if(fail){remove(argv[4]);return 1;}
    fprintf(stderr,"\nSUCCESS: %u chunks -> %llu bytes\n",count,(unsigned long long)total); return 0;
  }
  if (!strcmp(mode,"raw")) {
    if(argc!=7){fprintf(stderr,"usage: %s raw input offset packed_size output_size output\n",argv[0]);return 2;}
    FILE *f=fopen(argv[2],"rb"); if(!f){perror("fopen");return 2;}
    fseek(f,0,SEEK_END); long n=ftell(f); rewind(f); uint8_t *buf=malloc(n); if(!buf||fread(buf,1,n,f)!=(size_t)n){fprintf(stderr,"read failed\n");return 2;} fclose(f);
    unsigned off=(unsigned)strtoul(argv[3],NULL,0), packed=(unsigned)strtoul(argv[4],NULL,0), outsz=(unsigned)strtoul(argv[5],NULL,0);
    if((uint64_t)off+packed>(unsigned)n || !outsz || outsz>0x1000000 || packed<18){fprintf(stderr,"invalid bounds\n");return 2;}
    uint8_t *out=malloc(outsz); size_t got=0; int rc=decode_one(buf+off,packed,out,outsz,&got);
    if(rc || got!=outsz){fprintf(stderr,"decode error %d got %zu expected %u\n",rc,got,outsz);return 1;}
    FILE *o=fopen(argv[6],"wb"); if(!o){perror("output");return 2;} fwrite(out,1,got,o); fclose(o);
    fprintf(stderr,"SUCCESS: %zu bytes decoded from 0x%x\n",got,off); free(out);free(buf);return 0;
  }
  fprintf(stderr,"unknown mode\n"); return 2;
}
