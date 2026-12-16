`default_nettype none
// 25.2 MHz. The only external memory is a 23LC1024 preset to sequential SQI mode.
// UI7 = key held, UI6 = key event, UI[3:0] = key code. Reset releases the bus.
module tt_um_eggfly_tile8(input wire clk,rst_n,ena,input wire [7:0] ui_in,uio_in,
 output wire [7:0] uo_out,uio_out,uio_oe
`ifdef PROBE
 ,output wire [11:0] ip,output wire [7:0] accum,output wire retired,halted
`endif
);
reg [9:0] h,v;
wire [4:0] t=h[4:0],slot=h[9:5];
wire frame=h==799&&v==524;
wire line=v>=128&&v<384;
wire video=line&&slot>=1&&slot<=16;
wire snd=slot==0;
reg high;
reg [15:0] pair;
wire [3:0] xx=slot[3:0]-1'b1;
wire [5:0] yy=high?{~v[7],v[6:2]}:{1'b0,~v[7],v[6:3]};
wire [16:0] va={6'b100000,yy,high?xx:{1'b0,xx[3:1]},1'b0};
wire [2:0] bi=high?~h[4:2]:~h[5:3];
reg [1:0] rgb;
reg hs,vs;
assign uo_out={hs,rgb[0],rgb[0],rgb[1],vs,rgb[0],rgb[0],rgb[1]};
reg [15:0] phase;
reg [9:0] rate;
reg audio,on;
reg [11:0] pc,sr,ir;
reg [15:0] gp;
reg [7:0] rng;
reg guest;
reg [7:0] a,x;
reg [15:0] p;
reg c,pending,waiting,flag;
reg [3:0] op;
reg [3:0] dq;
reg cs,sck,drive;
wire [3:0] di=uio_in[3:0];
wire [15:0] ins={sr,di};
wire [3:0] code=ins[15:12];
wire [7:0] arg=ins[7:0];
wire [3:0] aluop=pending?op:code;
wire [7:0] data=pending?sr[11:4]:ins[11:8]==11?ir[7:0]:arg;wire [7:0] wave={sr[3:0],di};
wire sub=aluop==11;
wire [8:0] sum={1'b0,a}+{1'b0,data^{8{sub}}}+{8'b0,sub||(aluop==15&&c)};
wire [16:0] ma=sr[11:8]==9?{13'h1080,ir[11:8]}:
                sr[11:8]==10?{13'h1080,ir[7:4]}:sr[11:10]!=3?{6'b100001,sr[10:0]}:
                sr[9:8]==2?{9'h108,x}:sr[9:8]==3?{1'b1,sr[7:0],a}:{sr[8],p};
wire [16:0] bus=snd?{13'h1087,phase[15:12]}:video?va:guest?{1'b0,gp}:pending?ma:{4'hf,pc,1'b0};
wire wr=pending && op==9;
wire cpu=!snd&&!video&&!waiting&&(pending||slot!=24);
wire [3:0] sy=t[4:1];
reg [3:0] send;
always @* case(sy)
 0: send=0;
 1: send={3'b001,!wr};
 2: send=0;
 3: send={3'b0,bus[16]};
 4: send=bus[15:12];
 5: send=bus[11:8];
 6: send=bus[7:4];
 7: send=bus[3:0];
 8: send=a[7:4];
 default: send=a[3:0];
endcase
assign uio_out={audio,1'b0,cs,sck,dq};
assign uio_oe=(rst_n&&ena)?{4'b1011,{4{drive}}}:0;
wire last=t==28;
wire branch=code==0 || (code==1 && a==0)||(code==2 && a!=0)||(code==3 && c)||(code==4&&!c);
wire mem=code[3]&&ins[11:8]!=8 && ins[11:8]!=11;
`ifdef PROBE
assign ip=pc;assign accum=a;
assign retired=cpu&&last&&!guest&&!pending&&ins==16'h6007;
assign halted=cpu&&last&&!guest&&!pending&&ins==16'h6008;
`endif
always @(posedge clk or negedge rst_n)begin
 if(!rst_n)begin
  h<=0;v<=0;hs<=1;vs<=1;rgb<=0;drive<=0;cs<=1;sck<=0;dq<=0;
  high<=0;phase<=0;audio<=0;on<=0;rate<=65;
  gp<=16'h200;rng<=1;guest<=0;pc<=12'h090;pending<=0;waiting<=0;flag<=0;
 end else begin
  h<=h==799?0:h+1'b1;
  if(h==799)v<=frame?0:v+1'b1;
  if(frame)begin flag<=1;waiting<=0;end
  hs<=!(h>=656&&h<752);vs<=!(v>=490&&v<492);
  if(h[1:0]==0)rgb<=line&&h>=64&&h<576?{pair[{1'b0,bi}],pair[{1'b1,bi}]}:0;
  cs<=t>=30||(t>=22&&(wr||cs));
  sck<=t[0]&&(wr?t<20:t<28);
  if(!t[0])begin
    drive<=wr||t<16;
    dq<=send;
  end
  if(t==22||t==24||t==26||t==28)sr<={sr[7:0],di};
  if(last&&video)pair<=ins;
  if(snd&&t==24)begin
   phase<=on?phase+{6'b0,rate}:0;
   audio<=on&&wave[~phase[11:9]];
  end
  if(cpu&&last)begin
   if(guest)begin
    guest<=0;ir<=ins[11:0];gp<=gp+2;
    pc<={ins[15:12],8'b0};rng<={rng[6:0],rng[7]^rng[5]^rng[4]^rng[3]};
   end else begin
   pending<=!pending&&mem;
   if(!pending)begin
    op<=code;
    pc<=branch?ins[11:0]:code==5?{ins[11:8],a}:pc+1'b1;
    if(code==6)case(arg[3:0])
      0:p[7:0]<=a;
      1:p[15:8]<=a;
      2:x<=a;
      3:high<=a[0];
      4:on<=|a;
      5:rate<={rate[1:0],a};
      6:begin waiting<=!flag;flag<=0;end
      7:begin if(x==0)pc<=12'h080;else begin guest<=1;x<=x-1'b1;end end
      11:guest<=1;
      12:gp<={4'b0,ir};
      13:gp<=gp+2;
      14:gp[7:0]<=a;
      15:gp[15:8]<=a;
      9:p<=p+1'b1;
      10:flag<=0;
      default:;
    endcase
    if(code==7)case(arg[3:0])
      0:a<=p[7:0];
      1:a<=p[15:8];
      2:a<=x;
      3:a<=ui_in;
      4:a<={7'b0,c};
      5:a<={7'b0,flag};
      6:begin a<={1'b0,a[7:1]};c<=a[0];end
      7:begin a<={a[6:0],1'b0};c<=a[7];end
      8:a<=gp[7:0];
      9:a<=gp[15:8];
      10:a<={4'b0,ir[11:8]};
      11:a<={4'b0,ir[7:4]};
      12:a<={4'b0,ir[3:0]};
      13:a<=rng;
      default:a<=0;
    endcase
   end
   if(pending||(code[3]&&!mem))case(aluop)
    8:a<=data;
    10,11,15:{c,a}<=sum;
    12:a<=a&data;
    13:a<=a^data;
    14:a<=a|data;
    default:;
   endcase
   end
  end
 end
end
endmodule
