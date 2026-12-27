# Red ropes marking where the ticket line goes on a busy night.
def build(m):
    posts=[(-1.8,-.5),(-.6,-.5),(.6,-.5),(1.8,-.5),(1.8,.5),(.6,.5),(-.6,.5)]
    for x,d in posts:
        disc(m,(x,d,.02),.17,'iron',(0,0,.2,.2),16); rod(m,(x,d,0),(x,d,.98),.018,'steel_ticket_ropes',9); ball(m,(x,d,1.02),(.045,.045,.045),'steel_ticket_ropes',(0,0,1,1),10,8)
    for a,b in zip(posts,posts[1:]):
        for i in range(10):
            t0=i/10; t1=(i+1)/10
            p=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,.96-.16*4*t*(1-t))
            rod(m,p(t0),p(t1),.026,'soft_ticket_ropes',8)
    slab(m,V3((-2.15,-.72,0)),(.52,0,0),(0,-.04,.78),(0,-.025,0),'flat_ticket_ropes',r=(0,0,1,1),faces={'f':(0,0,1,1)})
def paint():
    pic=Image.new('RGB',(512,512),(28,26,54)); q=ImageDraw.Draw(pic)
    q.text((256,60),'TICKETS',font=font(76),fill=(255,220,150),anchor='ma'); q.multiline_text((256,190),'line starts\nhere',font=font(54,False),fill=(240,240,250),anchor='ma',align='center')
    q.polygon([(180,380),(340,380),(340,430),(400,430),(256,500),(112,430),(180,430)],fill=(255,220,150))
    s=np.full((128,128,3),(.50,.08,.16),'f4'); s*=(.7+.3*noise(128,128,[(14,1)],3))[...,None]
    g=np.full((128,128,3),(.72,.58,.28),'f4')
    return {'flat_ticket_ropes':np.asarray(pic,'f4')/255,'soft_ticket_ropes':s,'steel_ticket_ropes':g}
