"""クリスマスのひみつ  /  Pyxel Cube 3.0.8"""
import pyxel
try:
    from js import window
except ImportError:
    window = None
from pyxel.cube import Camera, Mat4, Mesh, Node, Vec3

SIZE = 320
FPS = 30
TREE_Z = -42
PITCH = 24
VIEW = 210
# ファイル名、飾る位置（足元）、倍率、傾き
ITEMS = [
    ("gingerbread_six_parts", 0, 77, -16, 1.28, -8),
    ("blue_ball_ornament_16", -23, 57, -12, 1.1, 0),
    ("candy_cane_24", 22, 51, -9, 1, -17),
    ("holly_berry_20", -27, 30, 4, 1, 18),
    ("christmas_stocking_20", 8, 29, 11, 1.12, -12),
    ("gift_box", 54, 0, -23, 1, 0),
]
# 追加色は夜空、板、木目、葉、星の順
EXTRA = [0x111831,0x1b2847,0x784037,0x9e5840,0xc98556,0xd89460,
         0xe49f67,0xffc285,0xb36a49,0x103933,0x135046,0x156450,
         0x1d7959,0x2f9666,0x57b875,0xffedaa,0x956043,0x40557a]
T = Mat4.from_translation
R = Mat4.from_euler

def ease(value):
    u = max(0, min(1, value))
    return u*u*(3-2*u)

def mix(a,b,u):
    return a*(1-u)+b*u

class Stage(Node):
    def __init__(self):
        super().__init__()
        self.shadows = []
        # 板の長さは基本72。段ごとに半枚分ずらして張る
        self.boards = []
        self.lines = []
        pyxel.rseed(51)
        for row in range(11):
            z = -77 + row * 14
            edges = (-92, -36, 36, 92)
            if row % 2:
                edges = (-92, -72, 0, 72, 92)
            for j in range(len(edges) - 1):
                x = edges[j]
                end = edges[j+1]
                color = (20, 21, 22, 21)[(row + j) % 4]
                self.boards.append((x, z, end, color))
                # 奥の縁に光を入れ、木目を板の中に収める
                self.lines.append((Vec3(x+1,.06,z+1.6), Vec3(end-1,.06,z+1.6), 23))
                for k in range(3):
                    start = pyxel.rndf(x+2, end-10)
                    depth = z + 4 + k*3 + pyxel.rndf(-.6,.6)
                    right = min(end-2, start + pyxel.rndf(6,24))
                    ink = 24 if k == 1 else 21 if color == 22 else color+1
                    self.lines.append((Vec3(start,.06,depth), Vec3(right,.06,depth+.4), ink))
        self.facets = []
        for bottom,top,radius,offset in [(23,94,56,0),(49,113,44,12),(75,132,31,0)]:
            tip = Vec3(0,top,TREE_Z)
            ring = []
            for j in range(24):
                a = j*15+offset
                r = radius if j%2==0 else radius*.89
                ring.append(Vec3(r*pyxel.sin(a),bottom+4*(j%2),TREE_Z+r*pyxel.cos(a)))
            for j in range(24):
                light = pyxel.sin(j*15+offset+12)
                c = 27+round(light*1.35)+j%2
                self.facets.append((ring[j],ring[j-1],tip,c))
                self.facets.append((ring[j-1],ring[j],Vec3(0,bottom+1,TREE_Z),25))

    def on_draw(self):
        self.shaded(False)
        self.box(T(Vec3(0,-4,0)), Vec3(184,4,154), 18)
        for x, z, end, color in self.boards:
            center = Vec3((x+end)/2, -1, z+7)
            self.box(T(center), Vec3(end-x-1, 2, 12.2), color)
            self.line(Vec3(x,.02,z), Vec3(end,.02,z), 18)
            self.line(Vec3(x,.02,z), Vec3(x,.02,z+14), 18)
        for start, finish, color in self.lines:
            self.line(start, finish, color)
        flat = R(Vec3(-90,0,0))
        self.elli(T(Vec3(-11,.16,TREE_Z-2))*flat,76,43,19)
        for x,z,w in self.shadows:
            self.elli(T(Vec3(x-2,.25,z))*flat,w,w*.52,19)
        self.box(T(Vec3(0,17,TREE_Z)),Vec3(16,34,16),18)
        for a,b,c,col in self.facets:
            self.tri(a,b,c,col)
            self.tri(b,a,c,col)
        # 枝に残る小さな電球
        for y,r in ((84,28),(57,41),(30,53)):
            for a in range(-75,76,30):
                point = Vec3(r*pyxel.sin(a),y+3*pyxel.cos(3*a),TREE_Z+r*pyxel.cos(a))
                self.circ(point,1.25,31 if a%4==1 else 10)
        # 表裏のある星
        center = Vec3(0,132,TREE_Z)
        for j in range(10):
            a = j*36
            r,s = (11,5) if j%2==0 else (5,11)
            v = center+Vec3(r*pyxel.sin(a),r*pyxel.cos(a),0)
            w = center+Vec3(s*pyxel.sin(a+36),s*pyxel.cos(a+36),0)
            self.tri(center,v,w,10+j%2*21)
            self.tri(center,w,v,10+j%2*21)

class Ornament(Node):
    def __init__(self, spec):
        super().__init__()
        name,x,y,z,self.scale,self.tilt = spec
        self.home = Vec3(x,y,z)
        path = f"assets/{name}.glb"
        mesh = Mesh.from_glb(path, fps=FPS)
        self.actor = Node.from_mesh(mesh)
        self.add_child(self.actor)
        self.motions = {}
        for motion in mesh.motions:
            self.motions[motion.name] = motion

    def pose(self,pos,angle,turn,scale):
        self.transform = T(pos)*R(Vec3(0,turn,angle))*Mat4.from_scale(Vec3(scale,scale,scale))

# タップした瞬間を0とする。時刻の単位はフレーム
DANCE = 84
BANG = 342
BLACKOUT = BANG + 30  # 音が1秒鳴った直後
DARK_FRAMES = 18  # 消灯時間（30フレームで1秒）
LIGHTS_ON = BLACKOUT + DARK_FRAMES
REBUILD = LIGHTS_ON + 18  # 0.6秒間、床に散らばった姿を見せる
RETURN = REBUILD + 18  # 0.6秒でひとつに戻る
HOME = RETURN + 60  # 2秒かけてツリーへ戻る
END = HOME + 30
CUES = {
    0: (0, "T120 @2 V48 O5 L8 C E G >C2 R4"),
    DANCE: (1, "T224 @2 V46 O5 L8 C E G R A G E R D F A R G4 E4 C E G"
    " >C <B A G E D F E D C4 R4 E G >C R D C <A G F A >D R C4 <G4 A G E C D E F D C2 R2"),
    BANG: (2, "T90 @1 V105 O2 L16 G C <C4"),
    LIGHTS_ON: (3, "T100 @1 V55 O4 L16 G R >C8 R4"),
    RETURN: (4, "T160 @2 V42 O4 L8 C R E R G R >C R E G >C2 R4"),
}

class App:
    def __init__(self):
        pyxel.init(SIZE,SIZE,title="クリスマスのひみつ",fps=FPS)
        # Web版ではブラウザのポインターを使い、二重表示を防ぐ
        pyxel.mouse(window is None)
        colors = list(pyxel.colors)+EXTRA
        self.n = len(colors)
        for i in range(self.n):
            c = colors[i]
            colors.append(((c>>16)//4+5)*65536+(((c>>8)&255)//4+6)*256+(c&255)//3+18)
        pyxel.colors[:] = colors
        self.dark = bytes.maketrans(bytes(range(self.n)),bytes(range(self.n,2*self.n)))
        for index,mml in CUES.values():
            pyxel.sounds[index].mml(mml)
        self.root = Node()
        self.cam = Camera()
        self.cam.far = 1000
        self.root.camera = self.cam
        self.stage = Stage()
        self.root.add_child(self.stage)
        self.items = []
        for spec in ITEMS:
            obj = Ornament(spec)
            if "holly" in spec[0]:
                obj.outline = 31
            self.root.add_child(obj)
            self.items.append(obj)
        self.frame = -1
        self.clock = 0
        self.reset_camera()
        pyxel.rseed(12)
        self.snow = []
        for i in range(94):
            self.snow.append((pyxel.rndi(0, SIZE - 1),pyxel.rndi(0, SIZE - 1),(.15, .3, .48)[pyxel.rndi(0, 2)]))
        self.arrange()
        if window is not None:
            window.showTree(False)
        pyxel.run(self.update, self.draw)

    def reset_camera(self):
        self.focus = 51
        self.focus_z = 0
        self.yaw,self.pitch,self.view = 0,PITCH,VIEW
        self.camera()

    def camera(self):
        target = Vec3(0,self.focus,self.focus_z)
        direction = Vec3(pyxel.sin(self.yaw)*pyxel.cos(self.pitch),pyxel.sin(self.pitch),pyxel.cos(self.yaw)*pyxel.cos(self.pitch))
        self.cam.transform = Mat4.look_at(target+direction*350,target)
        self.cam.ortho_size = self.view

    def screen_xy(self,pos):
        v = pos.to_local(self.cam.transform)
        return round(160+v.x*SIZE/self.view),round(160-v.y*SIZE/self.view)

    def tapped(self,x,y):
        # 先端から下枝まで、画面上の幅を変えて判定する
        cx,top = self.screen_xy(Vec3(0,142,TREE_Z))
        _,bottom = self.screen_xy(Vec3(0,19,TREE_Z+52))
        u = (y-top)/max(1,bottom-top)
        return 0<=u<=1 and abs(x-cx)<(10+51*u)*SIZE/self.view

    def update(self):
        self.clock += 1
        if self.frame < 0:
            play = pyxel.btnp(pyxel.KEY_SPACE)
            if window is None:
                if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
                    play = self.tapped(pyxel.mouse_x, pyxel.mouse_y)
            else:
                # ブラウザで集めた指の移動量とボタン操作を反映
                touch = window.treeInput
                self.yaw += touch.dx
                self.pitch += touch.dy
                self.view += touch.zoom
                if touch.reset:
                    self.reset_camera()
                self.camera()
                if touch.play or (touch.tap and self.tapped(touch.x, touch.y)):
                    play = True
                window.clearTreeInput()
            self.yaw = max(-40,min(40,self.yaw+pyxel.btn(pyxel.KEY_RIGHT)-pyxel.btn(pyxel.KEY_LEFT)))
            self.pitch = max(5,min(55,self.pitch+pyxel.btn(pyxel.KEY_UP)-pyxel.btn(pyxel.KEY_DOWN)))
            self.view = max(90,min(325,self.view+2*(pyxel.btn(pyxel.KEY_S)-pyxel.btn(pyxel.KEY_W))))
            self.camera()
            if pyxel.btnp(pyxel.KEY_R):
                self.reset_camera()
            if play:
                if window is not None:
                    window.showTree(True)
                self.frame = 0
                self.initial = self.yaw,self.pitch,self.view
        else:
            self.frame += 1
            if self.frame >= END:
                self.frame = -1
                if window is not None:
                    window.showTree(False)
                self.reset_camera()
        if self.frame in CUES:
            pyxel.play(0,CUES[self.frame][0])
        self.arrange()

    def arrange(self):
        f = self.frame
        if f>=0:
            yaw,pitch,view = self.initial
            u = ease(f/30)
            close = ease((f-BLACKOUT)/DARK_FRAMES)*(1-ease((f-REBUILD)/42))
            self.yaw = yaw*(1-u)
            self.pitch = mix(pitch,PITCH,u)
            dance = ease((f-DANCE)/48)*(1-ease((f-BANG+24)/36))
            self.focus = 51-23*dance-48*close
            self.focus_z = 42*close
            self.pitch += 11*dance+39*close
            self.view = mix(view,VIEW,u)-close*134-12*dance
            self.camera()
        self.stage.shadows = []
        for i,obj in enumerate(self.items):
            pos,angle,turn,scale = obj.home,obj.tilt,0,obj.scale
            if i==5:
                if DANCE<=f<BANG:
                    obj.actor.apply_motion(obj.motions["shake"],f-DANCE)
                else:
                    obj.actor.apply_motion(obj.motions["idle"],0)
                if f==BANG:
                    angle = 5
            elif f>=DANCE:
                t = min(f, BANG)-DANCE
                leap = ease((t-i*5)/32)
                beat = (t-38)*7
                # 五つの飾りが等間隔で一周し、正面に戻る
                phase = (0,-144,144,-72,72)[i]
                orbit = phase+360*ease((t-52)/191)
                x = 68*pyxel.sin(orbit)
                z = 44+22*pyxel.cos(orbit)
                walk = Vec3(x,abs(pyxel.sin(beat))*3,z)
                pos = mix(obj.home,walk,leap)+Vec3(0,16*pyxel.sin(180*leap),0)
                angle = mix(obj.tilt,8*pyxel.sin(beat+i*60),leap)
                turn = 360*ease((t-115-i*6)/30)
                if f<BANG:
                    obj.actor.apply_motion(obj.motions["walk"],t)
                else:
                    obj.actor.apply_motion(obj.motions["idle"],0)
                    if i:
                        back = ease((f-BLACKOUT)/(LIGHTS_ON-BLACKOUT))
                        pos = mix(pos,obj.home,back)
                        angle = mix(angle,obj.tilt,back)
                        turn = 0
                    else:
                        # 再点灯時には分解済み。分解モーションを逆再生して組み立てる。
                        pause = ease((f-BANG)/9)
                        pos = mix(pos,Vec3(0,0,43),pause)
                        angle *= 1-pause
                        turn = 0
                        if BLACKOUT <= f < RETURN:
                            step = max(0,f-REBUILD+1)
                            turn = -180*(1-ease(step/(RETURN-REBUILD)))
                            part_frame = round(33*(1-step/(RETURN-REBUILD)))
                            obj.actor.apply_motion(obj.motions["break_apart"],part_frame)
                        elif f >= RETURN:
                            back = ease((f-RETURN)/(HOME-RETURN))
                            pos = mix(pos,obj.home,back)+Vec3(-16*pyxel.sin(180*back),0,0)
                            angle = mix(5*pyxel.sin(720*back),obj.tilt,back)
            else:
                obj.actor.apply_motion(obj.motions["idle"],0)
                if i==0:
                    angle += 6*pyxel.sin(12*max(f-28,0))
            obj.pose(pos,angle,180+turn,scale)
            if i == 0 and LIGHTS_ON <= f < REBUILD:
                for x,z,w in ((0,-10,9),(0,2,10),(-18,-4,7),(18,-4,7),(-11,11,7),(11,11,7)):
                    self.stage.shadows.append((pos.x-x*scale,pos.z+z*scale,w*scale))
            elif pos.y < 25:
                self.stage.shadows.append((pos.x,pos.z,20-pos.y*.5))
        self.root.update()

    def draw(self,controls=True):
        if BLACKOUT <= self.frame < LIGHTS_ON:
            pyxel.cls(0)
            return
        pyxel.cls(16)
        for x,y,speed in self.snow:
            y = (y+self.clock*speed)%SIZE
            pyxel.pset(x,y,33 if speed<.3 else 6)
            if speed>.4 and pyxel.sin(self.clock*3+x)>0.86:
                pyxel.line(x-1,y,x+1,y,7)
                pyxel.line(x,y-1,x,y+1,7)
        self.root.draw(0,0,SIZE,SIZE)
        f = self.frame
        if 0<=f<DANCE:
            # 暗転。円の内側だけ元の色を残す
            x,y = self.screen_xy(Vec3(0,92,-16))
            radius = int(370*(1-ease(f/21))+37*ease((f-20)/12)+340*ease((f-65)/19))
            buf = memoryview(pyxel.screen.data_ptr()).cast('B')
            src = bytes(buf)
            buf[:] = src.translate(self.dark)
            for row in range(max(0,y-radius),min(SIZE,y+radius+1)):
                w = int((radius**2-(row-y)**2)**.5)
                a,b = max(0,x-w),min(SIZE,x+w+1)
                if b>a:
                    k = row*SIZE
                    buf[k+a:k+b] = src[k+a:k+b]
        if BANG<=f<BANG+8:
            x,y = self.screen_xy(Vec3(0,24,54))
            for a in range(20,170,35):
                r = 14+3*(f-BANG)
                pyxel.line(x+r*pyxel.cos(a),y-r*pyxel.sin(a),x+(r+8)*pyxel.cos(a),y-(r+8)*pyxel.sin(a),10)
        if controls and f<0 and window is None:
            pyxel.rect(0,301,SIZE,19,16)
            pyxel.text(12,308,"W/S ZOOM    ARROWS VIEW    R RESET",6)
            pyxel.text(204,308,"TAP TREE / SPACE",31)

App()
