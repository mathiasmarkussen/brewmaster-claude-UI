#ifndef MODELLISTENER_HPP
#define MODELLISTENER_HPP

#include <gui/model/Model.hpp>

class ModelListener
{
public:
    ModelListener() : model(0) {}
    
    virtual ~ModelListener() {}

    void bind(Model* m)
    {
        model = m;
    }

    /**
     * Called by Model::tick() after a temperature sample is produced.
     * Override in a presenter to push the new channel state to the UI.
     */
    virtual void onModelTick() {}
protected:
    Model* model;
};

#endif // MODELLISTENER_HPP
