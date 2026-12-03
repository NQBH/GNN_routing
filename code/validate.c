/* Standalone C23 validator. Read exactly one certificate from standard input.
   Do not use the C++ DP, predecessor trace, or its parsing code. */
#include <ctype.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

constexpr int MAX_CUSTOMERS = 16;
constexpr int SIZE = MAX_CUSTOMERS + 1; /* includes the depot */
typedef struct { int left, right, service; } Window;
static void fail(const char *s){fprintf(stderr,"ERROR: %s\n",s);exit(2);}
static void invalid(const char *s){printf("INVALID %s\n",s);exit(1);}
static int word(FILE *f,char s[32]){
    int c;size_t n=0;bool bad=false;
    do {c=fgetc(f);} while(c!=EOF && isspace((unsigned char)c));
    if(c==EOF){if(ferror(f)) fail("input read error");return 0;}
    do{
        if(c<33 || c>126 || n>=12) bad=true;
        else s[n++]=(char)c;
        c=fgetc(f);
    }while(c!=EOF && !isspace((unsigned char)c));
    if(c==EOF && ferror(f)) fail("input read error");
    if(bad) {s[0]='?';s[1]=0;} else s[n]=0;
    return 1;
}
static int number(FILE *f,int lo,int hi,int receipt){
    char b[32],*tail;long val;
    if(!word(f,b)) goto error;
    size_t k=b[0]=='-'?1:0;
    if(!b[k]) goto error;
    for(;b[k];++k) if(!isdigit((unsigned char)b[k])) goto error;
    errno=0;val=strtol(b,&tail,10);
    if(errno || *tail || val<lo || val>hi) goto error;
    return (int)val;
error:
    if(receipt) invalid("format");
    fail("bad integer in instance/support");return 0;
}
int main(int argc,char **argv){
    if(argc!=2 && argc!=3) fail("usage: validate INSTANCE [SUPPORT] < receipt");
    FILE *f=fopen(argv[1],"r"); if(!f) fail("cannot open instance");
    int n=number(f,1,MAX_CUSTOMERS,0),m=n+1;
    Window w[SIZE];int d[SIZE][SIZE],mask[SIZE][SIZE],route[SIZE+1],seen[SIZE]={0};
    char buf[32];
    for(int j=0;j<m;++j){
        w[j].left=number(f,0,1000000,0);w[j].right=number(f,0,1000000,0);
        w[j].service=number(f,0,1000000,0);
        if(w[j].left>w[j].right || (j==0 && (w[j].left || w[j].service))) fail("invalid window/depot");
    }
    for(int i=0;i<m;++i) for(int j=0;j<m;++j){
        d[i][j]=number(f,-1,1000000,0);if(i==j && d[i][j]) fail("diagonal must be zero");
        mask[i][j]=1;
    }
    if(word(f,buf)) fail("extra instance data");
    fclose(f);
    if(argc==3){
        f=fopen(argv[2],"r");if(!f) fail("cannot open support");
        for(int i=0;i<m;++i) for(int j=0;j<m;++j) mask[i][j]=number(f,0,1,0);
        if(word(f,buf)) fail("extra support data");
        fclose(f);
    }
    if(!word(stdin,buf)){puts("NO_RETURN");return 3;}
    if(!strcmp(buf,"NO_TOUR")){
        if(word(stdin,buf)) invalid("format");
        puts("NO_WITNESS");return 3;
    }
    if(strcmp(buf,"ROUTE")) invalid("format");
    int claim=number(stdin,0,1000000,1);
    for(int k=0;k<=m;++k) route[k]=number(stdin,0,n,1);
    if(word(stdin,buf)) invalid("format");
    if(route[0]!=0 || route[m]!=0) invalid("depot_endpoints");
    for(int k=1;k<m;++k){
        int j=route[k];if(!j || seen[j]) invalid("visits");
        seen[j]=1;
    }
    long long now=0,travel=0;bool supported=true;
    for(int k=1;k<=m;++k){
        int i=route[k-1],j=route[k];
        if(d[i][j]<0) invalid("physical_arc");
        if(!mask[i][j]) supported=false;
        now+=d[i][j];travel+=d[i][j];
        if(now<w[j].left) now=w[j].left;
        if(now>w[j].right) invalid(j?"service_start_window":"return_deadline");
        now+=w[j].service;
    }
    if(now!=claim) invalid("stated_return");
    printf("VALID return=%lld travel=%lld support=%s\n",now,travel,supported?"yes":"no");return 0;
}
