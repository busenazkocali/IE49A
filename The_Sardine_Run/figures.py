import matplotlib.pyplot as plt
import numpy as np
from boids import BASE, CASES, OUT, TAIL

def read(label):
    return np.load(OUT / (label.replace(" ","_").replace("=","")+".npz"))

def render():
    plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,
                         "axes.grid":True,"grid.alpha":.2})
    rules = list(CASES)[:4]
    fig, ax = plt.subplots(3,1,figsize=(9,7),sharex=True,layout="constrained")
    for label in rules:
        series=read(label)["series"]
        t=np.arange(series.shape[1])*BASE.dt
        for k, axis in enumerate(ax):
            mean,std=series[:,:,k].mean(axis=0),series[:,:,k].std(axis=0,ddof=1)
            line,=axis.plot(t,mean,label=label)
            low=np.maximum(0,mean-std)
            high=mean+std if k==1 else np.minimum(1,mean+std)
            axis.fill_between(t,low,high,color=line.get_color(),alpha=.12)
    for axis, ylabel in zip(ax,["Polarisation","Nearest distance","Unsafe share"]):
        axis.set_ylabel(ylabel)
        axis.axvspan(37.5,50,color="grey",alpha=.1)
    ax[0].legend(ncol=2,fontsize=9)
    ax[-1].set_xlabel("Simulation time")
    fig.savefig(OUT/"time_series.png",dpi=160)
    for experiment, xs in [("E5",[20,50,100,200]),("E6",[8,14,22,32,44])]:
        param = "N" if experiment=="E5" else "R"
        values=np.stack([read(f"{experiment} {param}={x}")["series"][:,TAIL].mean(axis=1)
                         for x in xs])
        fig, axes=plt.subplots(1,3,figsize=(10,3),layout="constrained")
        for k,(axis,ylabel) in enumerate(zip(axes,["Polarisation","Nearest distance","Unsafe share"])):
            axis.errorbar(xs,values[:,:,k].mean(axis=1),yerr=values[:,:,k].std(axis=1,ddof=1),
                          fmt="o-",capsize=4,color="#117c77")
            axis.set(xlabel=param,ylabel=ylabel,xticks=xs)
        fig.savefig(OUT/f"{experiment}.png",dpi=160)
    fig, axes = plt.subplots(2,2,figsize=(7,7),layout="constrained")
    for label, axis in zip(rules,axes.flat):
        x=read(label)["positions"]
        for agent in range(12):
            trail=x[:,agent].copy()
            jumps=np.flatnonzero((np.abs(np.diff(trail,axis=0))>50).any(axis=1))+1
            for segment in np.split(trail,jumps):
                axis.plot(*segment.T,lw=.65,alpha=.65)
        axis.set(title=label,xlim=(0,100),ylim=(0,100),aspect="equal")
    fig.savefig(OUT/"trajectories.png",dpi=160)

if __name__=="__main__":
    render()
